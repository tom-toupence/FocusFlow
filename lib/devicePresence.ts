"use client";

// Appareils connectés, côté navigateur : battement de cet appareil, session
// publiée par l'onglet /session, et alertes en direct (« Une session a démarré
// sur… », « Nouvel appareil connecté : … »). Tout passe par lib/db.ts (no-op
// sans Supabase). Coût tenu bas : un battement d'appareil toutes les 2 min au
// plus par navigateur (onglet visible), et Realtime ne diffuse que les événements.

import { getCurrentUserId } from "@/lib/authState";
import { currentDeviceInfo, deviceAlert, getDeviceId } from "@/lib/device";
import {
  endMyDeviceSessionOnExit, setMyDeviceSession, subscribeDeviceEvents, touchMyDevice,
  type DeviceIdentity, type DeviceSessionState,
} from "@/lib/db";
import { toast } from "@/components/Toast";

/** Alertes déjà montrées (clés), partagées entre onglets. */
export const DEVICE_ALERTS_KEY = "focusflow-device-alerts";
/** Dernier battement d'appareil envoyé par ce navigateur (epoch ms), partagé entre onglets. */
export const DEVICE_BEAT_KEY = "focusflow-device-beat-at";
export const DEVICE_BEAT_MS = 2 * 60_000;
export const SESSION_BEAT_MS = 60_000;
const MAX_ALERT_KEYS = 100;

export function thisDevice(): DeviceIdentity {
  const info = currentDeviceInfo();
  return { deviceId: getDeviceId(), label: info.label, kind: info.kind };
}

let memoryBeatAt = 0;

/**
 * last_seen de cet appareil. Seulement depuis un onglet visible, et au plus une
 * fois toutes les 2 min pour tout le navigateur (horodatage partagé).
 */
export function beatDevice(): void {
  const uid = getCurrentUserId();
  if (!uid || typeof document === "undefined" || document.visibilityState !== "visible") return;
  const now = Date.now();
  let last = memoryBeatAt;
  try { last = Math.max(last, Number(localStorage.getItem(DEVICE_BEAT_KEY)) || 0); } catch { /* stockage bloqué */ }
  if (now - last < DEVICE_BEAT_MS - 5_000) return;
  memoryBeatAt = now;
  try { localStorage.setItem(DEVICE_BEAT_KEY, String(now)); } catch { /* stockage bloqué */ }
  void touchMyDevice(thisDevice());
}

type TabMsg = { t: "hello" | "here" | "bye"; id: string };

/**
 * Session de cet appareil, tenue par l'onglet /session : publiée à chaque
 * changement et toutes les 60 s (battement de session). À la sortie ou au
 * pagehide, effacée par un envoi keepalive, SAUF si un autre onglet /session
 * de ce navigateur est encore ouvert (comptés par BroadcastChannel).
 */
export function startSessionPresence(): { update: (s: Omit<DeviceSessionState, "inSession">) => void; stop: () => void } {
  const tabId = crypto.randomUUID();
  const others = new Set<string>();
  let latest: DeviceSessionState | null = null;
  let stopped = false;

  let bc: BroadcastChannel | null = null;
  try { bc = typeof BroadcastChannel === "undefined" ? null : new BroadcastChannel("ff-session-tabs"); } catch { bc = null; }
  const post = (t: TabMsg["t"]) => { try { bc?.postMessage({ t, id: tabId } satisfies TabMsg); } catch { /* canal fermé */ } };
  if (bc) {
    bc.onmessage = (e: MessageEvent<TabMsg>) => {
      const m = e.data;
      if (!m || typeof m.id !== "string" || m.id === tabId) return;
      if (m.t === "hello") { others.add(m.id); post("here"); }
      else if (m.t === "here") others.add(m.id);
      else if (m.t === "bye") {
        others.delete(m.id);
        // L'autre onglet est parti sans effacer : on republie pour rester à jour.
        if (latest && !stopped) void publish(latest);
      }
    };
  }
  post("hello");

  const publish = (s: DeviceSessionState) => {
    if (!getCurrentUserId()) return Promise.resolve();
    return setMyDeviceSession(thisDevice(), s);
  };
  const clearIfLast = () => {
    if (others.size === 0 && getCurrentUserId()) endMyDeviceSessionOnExit(thisDevice());
  };

  const beat = setInterval(() => { if (latest) void publish(latest); }, SESSION_BEAT_MS);
  const onHide = () => { post("bye"); clearIfLast(); };
  const onShow = (e: PageTransitionEvent) => {
    if (!e.persisted) return;
    post("hello");
    if (latest) void publish(latest);
  };
  window.addEventListener("pagehide", onHide);
  window.addEventListener("pageshow", onShow);

  return {
    update(s) {
      if (stopped) return;
      latest = { ...s, inSession: true };
      void publish(latest);
    },
    stop() {
      if (stopped) return;
      stopped = true;
      clearInterval(beat);
      window.removeEventListener("pagehide", onHide);
      window.removeEventListener("pageshow", onShow);
      post("bye");
      clearIfLast();
      try { bc?.close(); } catch { /* déjà fermé */ }
    },
  };
}

function readSeen(): string[] {
  try {
    const v = JSON.parse(localStorage.getItem(DEVICE_ALERTS_KEY) ?? "[]");
    return Array.isArray(v) ? v.filter((x): x is string => typeof x === "string") : [];
  } catch {
    return [];
  }
}

const memorySeen = new Set<string>();

/** Écoute les événements de mes appareils et montre chaque alerte une fois. Renvoie l'arrêt. */
export function watchMyDevices(userId: string): () => void {
  const selfId = getDeviceId();
  return subscribeDeviceEvents(userId, (event) => {
    // Un toast dans un onglet caché disparaît sans être vu : seul l'onglet
    // visible le montre (et deux onglets ne l'affichent pas en double).
    if (document.visibilityState !== "visible") return;
    const seen = new Set([...readSeen(), ...memorySeen]);
    const alert = deviceAlert({ event, selfId, seen });
    if (!alert) return;
    memorySeen.add(alert.key);
    try { localStorage.setItem(DEVICE_ALERTS_KEY, JSON.stringify([...readSeen(), alert.key].slice(-MAX_ALERT_KEYS))); } catch { /* stockage bloqué */ }
    toast({ title: alert.title, accent: alert.kind === "new" ? "amber" : "sky" });
  });
}
