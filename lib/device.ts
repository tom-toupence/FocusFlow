// Identité de l'appareil (ce navigateur) pour « Appareils connectés ».
// Le libellé et le type se déduisent du user agent (fonctions pures, testées) ;
// l'id est un UUID tiré une fois et gardé dans ce navigateur.

export type DeviceKind = "phone" | "tablet" | "desktop";

export const DEVICE_ID_KEY = "focusflow-device-id";

export interface DeviceInfo {
  label: string;
  kind: DeviceKind;
}

/** Navigateur lisible. L'ordre compte : Edge et Opera se disent aussi Chrome, Chrome se dit aussi Safari. */
function browserName(ua: string): string {
  if (/\bEdg(e|A|iOS)?\//.test(ua)) return "Edge";
  if (/\b(OPR|OPiOS|Opera)\//.test(ua)) return "Opera";
  if (/\bSamsungBrowser\//.test(ua)) return "Samsung Internet";
  if (/\b(Firefox|FxiOS)\//.test(ua)) return "Firefox";
  if (/\b(Chrome|CriOS|Chromium)\//.test(ua)) return "Chrome";
  if (/\bSafari\//.test(ua) || /\bAppleWebKit\//.test(ua)) return "Safari";
  return "Navigateur";
}

function isIpadDesktopMode(ua: string, maxTouchPoints: number): boolean {
  // iPadOS 13+ se présente comme un Mac : seul le tactile le trahit.
  return /\bMacintosh\b/.test(ua) && maxTouchPoints > 1;
}

function systemAndKind(ua: string, maxTouchPoints: number): { os: string; kind: DeviceKind } {
  if (/\biPhone\b|\biPod\b/.test(ua)) return { os: "iPhone", kind: "phone" };
  if (/\biPad\b/.test(ua) || isIpadDesktopMode(ua, maxTouchPoints)) return { os: "iPad", kind: "tablet" };
  if (/\bAndroid\b/.test(ua)) {
    // Les tablettes Android n'ont pas « Mobile » dans leur user agent.
    return /\bMobile\b/.test(ua) ? { os: "Android", kind: "phone" } : { os: "tablette Android", kind: "tablet" };
  }
  if (/\bCrOS\b/.test(ua)) return { os: "ChromeOS", kind: "desktop" };
  if (/\bWindows\b/.test(ua)) return { os: "Windows", kind: "desktop" };
  if (/\bMacintosh\b|\bMac OS X\b/.test(ua)) return { os: "Mac", kind: "desktop" };
  if (/\bLinux\b|\bX11\b/.test(ua)) return { os: "Linux", kind: "desktop" };
  return { os: "", kind: "desktop" };
}

/** « Firefox sur Windows », « Safari sur iPhone », « Chrome sur Android »… */
export function describeDevice(ua: string, maxTouchPoints = 0): DeviceInfo {
  const u = ua ?? "";
  const browser = browserName(u);
  const { os, kind } = systemAndKind(u, maxTouchPoints);
  return { label: os ? `${browser} sur ${os}` : browser, kind };
}

/** UUID v4 attendu (ce que crypto.randomUUID produit). */
export function isDeviceId(v: unknown): v is string {
  return typeof v === "string" && /^[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$/i.test(v);
}

/** Id stable de ce navigateur (tiré au premier appel). Sans stockage : un id par chargement. */
let memoryId: string | null = null;
export function getDeviceId(storage: Pick<Storage, "getItem" | "setItem"> | null = safeLocalStorage()): string {
  try {
    const saved = storage?.getItem(DEVICE_ID_KEY);
    if (isDeviceId(saved)) return saved;
  } catch { /* stockage bloqué */ }
  const id = memoryId ?? crypto.randomUUID();
  memoryId = id;
  try { storage?.setItem(DEVICE_ID_KEY, id); } catch { /* stockage bloqué */ }
  return id;
}

function safeLocalStorage(): Storage | null {
  try { return typeof localStorage === "undefined" ? null : localStorage; } catch { return null; }
}

/** Cet appareil, côté navigateur. */
export function currentDeviceInfo(): DeviceInfo {
  if (typeof navigator === "undefined") return { label: "Navigateur", kind: "desktop" };
  return describeDevice(navigator.userAgent, navigator.maxTouchPoints ?? 0);
}

/** « il y a 3 min », « il y a 2 h », « il y a 4 j ». */
export function agoLabel(ms: number, now: number): string {
  const s = Math.max(0, Math.round((now - ms) / 1000));
  if (s < 60) return "à l'instant";
  const m = Math.round(s / 60);
  if (m < 60) return `il y a ${m} min`;
  const h = Math.round(m / 60);
  if (h < 24) return `il y a ${h} h`;
  return `il y a ${Math.round(h / 24)} j`;
}

/** Clé de déduplication d'une alerte : (appareil, début de session) ou l'événement. */
export function alertKey(e: { id: number; deviceId: string; kind: "new" | "session"; sessionStartedAt: number | null }): string {
  return e.kind === "session" ? `s:${e.deviceId}:${e.sessionStartedAt ?? `e${e.id}`}` : `n:${e.id}`;
}

/**
 * Alerte à montrer pour un événement reçu en direct, ou null : jamais pour cet
 * appareil, jamais deux fois pour la même clé (onglets, rediffusion).
 */
export function deviceAlert(args: {
  event: { id: number; deviceId: string; kind: "new" | "session"; label: string; sessionStartedAt: number | null };
  selfId: string;
  seen: ReadonlySet<string>;
}): { key: string; kind: "new" | "session"; title: string } | null {
  const { event, selfId, seen } = args;
  if (event.deviceId === selfId) return null;
  const key = alertKey(event);
  if (seen.has(key)) return null;
  return event.kind === "new"
    ? { key, kind: "new", title: `Nouvel appareil connecté : ${event.label}` }
    : { key, kind: "session", title: `Une session a démarré sur ${event.label}` };
}
