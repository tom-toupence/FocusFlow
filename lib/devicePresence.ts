"use client";

// Appareils connectés, côté navigateur : battement de cet appareil, session
// publiée par /session, et alertes en direct (« Une session a démarré sur… »,
// « Nouvel appareil connecté : … »). Tout passe par lib/db.ts (no-op sans Supabase).

import { getCurrentUserId } from "@/lib/authState";
import { currentDeviceInfo, deviceAlert, getDeviceId } from "@/lib/device";
import {
  fetchMyDevices, subscribeMyDevices, upsertMyDevice, type DeviceSessionState,
} from "@/lib/db";
import { toast } from "@/components/Toast";

/** Appareils déjà vus par ce navigateur, par compte : { [userId]: deviceId[] }. */
export const KNOWN_DEVICES_KEY = "focusflow-known-devices";
const MAX_KNOWN = 50;

export function thisDevice() {
  const info = currentDeviceInfo();
  return { deviceId: getDeviceId(), label: info.label, kind: info.kind };
}

/** last_seen de cet appareil (appelé au rythme de la présence). */
export function beatDevice(): void {
  const uid = getCurrentUserId();
  if (uid) void upsertMyDevice(uid, thisDevice());
}

/** Session de cet appareil, publiée par /session (inSession:false pour l'effacer). */
export function publishDeviceSession(state: DeviceSessionState): void {
  const uid = getCurrentUserId();
  if (uid) void upsertMyDevice(uid, thisDevice(), state);
}

function readKnown(userId: string): Set<string> | null {
  try {
    const all = JSON.parse(localStorage.getItem(KNOWN_DEVICES_KEY) ?? "{}") as Record<string, unknown>;
    const list = all?.[userId];
    return Array.isArray(list) ? new Set(list.filter((x): x is string => typeof x === "string")) : null;
  } catch {
    return null;
  }
}

function writeKnown(userId: string, known: Set<string>): void {
  try {
    const all = JSON.parse(localStorage.getItem(KNOWN_DEVICES_KEY) ?? "{}") as Record<string, unknown>;
    all[userId] = [...known].slice(-MAX_KNOWN);
    localStorage.setItem(KNOWN_DEVICES_KEY, JSON.stringify(all));
  } catch { /* stockage bloqué : alertes « nouvel appareil » au mieux */ }
}

/**
 * Écoute mes appareils en direct. Au premier passage sur ce navigateur, les
 * appareils existants deviennent « connus » sans alerte. Renvoie l'arrêt.
 */
export function watchMyDevices(userId: string): () => void {
  const selfId = getDeviceId();
  const inSession = new Map<string, boolean>();
  let known = readKnown(userId);
  let stopped = false;
  let unsubscribe: () => void = () => {};

  void fetchMyDevices(userId).then((devices) => {
    if (stopped) return;
    for (const d of devices) inSession.set(d.deviceId, d.inSession);
    if (!known) known = new Set(devices.map((d) => d.deviceId));
    known.add(selfId);
    writeKnown(userId, known);

    unsubscribe = subscribeMyDevices(userId, (device, event) => {
      if (!known) return;
      // Appareil retiré (déconnecté) : s'il revient, c'est une nouvelle connexion.
      if (event === "DELETE") {
        inSession.delete(device.deviceId);
        if (device.deviceId !== selfId && known.delete(device.deviceId)) writeKnown(userId, known);
        return;
      }
      const alert = deviceAlert({ device, selfId, known, wasInSession: inSession.get(device.deviceId) ?? false });
      inSession.set(device.deviceId, device.inSession);
      if (!known.has(device.deviceId)) {
        known.add(device.deviceId);
        writeKnown(userId, known);
      }
      if (alert) toast({ title: alert.title, accent: alert.kind === "new" ? "amber" : "sky" });
    });
  });

  return () => {
    stopped = true;
    unsubscribe();
  };
}
