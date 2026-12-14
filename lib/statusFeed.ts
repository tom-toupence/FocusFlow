// Lien de statut (widgets iPhone) : le JSON lu par la route publique
// app/api/status/[token]. Tout est pur ici (testé) : la route ne fait que lire
// les lignes et appeler buildStatusFeed. Seuls les champs ci-dessous sortent :
// jamais les tâches, le journal, les projets ni l'historique.

export const STATUS_FEED_VERSION = 1;
export const DEFAULT_TIME_ZONE = "Europe/Paris";
/** Battement de l'onglet /session plus vieux : session finie (onglet fermé sans au revoir). */
export const SESSION_STALE_MS = 3 * 60_000;
/** Téléphone verrouillé (onglet suspendu) : on croit encore la fin connue du cycle, 15 min au plus. */
export const SESSION_LOCKED_MAX_MS = 15 * 60_000;
/** Un appareil vu pour la première fois il y a moins de 48 h est « nouveau ». */
export const NEW_DEVICE_MS = 48 * 3600_000;
const MAX_DEVICES = 10;
const MAX_ROUTINES = 12;

// ─── Jeton ────────────────────────────────────────────────────────────────────

/** 32 octets en base64url sans remplissage = 43 caractères. */
export const STATUS_TOKEN_RE = /^[A-Za-z0-9_-]{43}$/;

export function isStatusToken(v: unknown): v is string {
  return typeof v === "string" && STATUS_TOKEN_RE.test(v);
}

// ─── Fuseau et dates ──────────────────────────────────────────────────────────

/** Fuseau IANA reconnu par Intl, sinon le défaut (Europe/Paris). */
export function validTimeZone(tz: string | null | undefined): string {
  if (typeof tz !== "string" || !tz || tz.length > 64 || !/^[A-Za-z0-9_+\-/]+$/.test(tz)) return DEFAULT_TIME_ZONE;
  try {
    return new Intl.DateTimeFormat("en-US", { timeZone: tz }).resolvedOptions().timeZone || DEFAULT_TIME_ZONE;
  } catch {
    return DEFAULT_TIME_ZONE;
  }
}

/** Date locale « YYYY-MM-DD » de l'instant `ms` dans le fuseau `tz`. */
export function dateInZone(ms: number, tz: string): string {
  const parts = new Intl.DateTimeFormat("en-CA", { timeZone: tz, year: "numeric", month: "2-digit", day: "2-digit" }).formatToParts(ms);
  const get = (t: string) => parts.find((p) => p.type === t)?.value ?? "";
  return `${get("year")}-${get("month")}-${get("day")}`;
}

/** Décale une date « YYYY-MM-DD » de `days` jours (calendrier, sans fuseau). */
export function shiftDate(date: string, days: number): string {
  const [y, m, d] = date.split("-").map(Number);
  const t = new Date(Date.UTC(y, m - 1, d + days));
  return t.toISOString().slice(0, 10);
}

// ─── Lignes lues en base ──────────────────────────────────────────────────────

export interface DeviceRow {
  device_id: string;
  label: string | null;
  kind: string | null;
  first_seen: number | string | null;
  last_seen: number | string | null;
  in_session: boolean | null;
  session_running?: boolean | null;
  session_heartbeat?: number | string | null;
  session_started_at: number | string | null;
  session_ends_at: number | string | null;
  session_mode: string | null;
  activity: string | null;
}

export interface WorkRow {
  date: string;
  sessions: number | null;
  minutes_worked: number | null;
}

// ─── Sortie ───────────────────────────────────────────────────────────────────

export type FeedKind = "phone" | "tablet" | "desktop";
export type FeedMode = "work" | "short-break" | "long-break" | "flow";

export interface StatusFeed {
  v: 1;
  now: string;
  session: {
    active: boolean;
    device: string;
    kind: FeedKind;
    mode: FeedMode;
    startedAt: string | null;
    endsAt: string | null;
    activity: string | null;
  } | null;
  devices: { label: string; kind: FeedKind; lastSeen: string | null; inSession: boolean; isNew: boolean }[];
  today: {
    date: string;
    minutes: number;
    sessions: number;
    goal: { unit: "minutes" | "pomodoros"; target: number } | null;
    streak: number;
  };
  week: { date: string; minutes: number }[];
  routines: { id: string; name: string; color: string | null; launchUrl: string }[];
}

export interface StatusInput {
  now: number;
  timeZone: string;
  /** Origine de la requête (https://focusflow.app) pour les liens de lancement. */
  origin: string;
  devices: DeviceRow[];
  work: WorkRow[];
  /** Valeur `user_state.goal` : { unit, target }. */
  goal: unknown;
  /** Valeur `user_state.routines` : { routines: Routine[] }. */
  routines: unknown;
}

const num = (v: unknown): number => {
  const n = Number(v);
  return Number.isFinite(n) ? n : 0;
};
const iso = (ms: number): string | null => (ms > 0 ? new Date(ms).toISOString() : null);
const kindOf = (k: unknown): FeedKind => (k === "phone" || k === "tablet" ? k : "desktop");
const modeOf = (m: unknown): FeedMode =>
  m === "short-break" || m === "long-break" || m === "flow" ? m : "work";
const text = (v: unknown, max: number): string | null =>
  typeof v === "string" && v.trim() ? v.trim().slice(0, max) : null;

function goalOf(v: unknown): StatusFeed["today"]["goal"] {
  const g = v as { unit?: unknown; target?: unknown } | null;
  if (!g || typeof g !== "object") return null;
  if (g.unit !== "minutes" && g.unit !== "pomodoros") return null;
  const target = Math.round(num(g.target));
  return target > 0 ? { unit: g.unit, target } : null;
}

function routinesOf(v: unknown, origin: string): StatusFeed["routines"] {
  const list = (v as { routines?: unknown } | null)?.routines;
  if (!Array.isArray(list)) return [];
  const out: StatusFeed["routines"] = [];
  for (const r of list) {
    const id = text((r as { id?: unknown })?.id, 80);
    const name = text((r as { name?: unknown })?.name, 60);
    if (!id || !name) continue;
    const c = (r as { color?: unknown }).color;
    out.push({
      id,
      name,
      color: typeof c === "string" && /^#[0-9a-fA-F]{3,8}$/.test(c) ? c : null,
      launchUrl: `${origin}/go?routine=${encodeURIComponent(id)}`,
    });
    if (out.length >= MAX_ROUTINES) break;
  }
  return out;
}

/**
 * Session encore en cours : l'onglet /session a battu il y a moins de 3 min.
 * Un téléphone verrouillé ne bat plus (Safari suspend l'onglet) : si son dernier
 * battement a moins de 15 min et que le minuteur tournait, on croit la fin
 * connue du cycle (plus 3 min) ; en Flowtime (pas de fin), la même borne de
 * 15 min. Partagé avec la liste des appareils du profil.
 */
export function isSessionLive(
  d: { inSession: boolean; running: boolean; heartbeat: number; endsAt: number | null; mode: string | null },
  now: number,
): boolean {
  if (!d.inSession || !d.heartbeat) return false;
  const age = now - d.heartbeat;
  if (age < SESSION_STALE_MS) return true;
  if (age >= SESSION_LOCKED_MAX_MS || !d.running) return false;
  if (d.endsAt) return now < d.endsAt + SESSION_STALE_MS;
  return d.mode === "flow";
}

function liveSession(d: DeviceRow, now: number): boolean {
  return isSessionLive({
    inSession: !!d.in_session,
    running: d.session_running !== false,
    heartbeat: num(d.session_heartbeat),
    endsAt: num(d.session_ends_at) || null,
    mode: d.session_mode,
  }, now);
}

export function buildStatusFeed(input: StatusInput): StatusFeed {
  const { now, timeZone, origin } = input;
  const today = dateInZone(now, timeZone);

  // Minutes et sessions par date (les dates sont celles du client qui a crédité).
  const byDate = new Map<string, { minutes: number; sessions: number }>();
  for (const w of input.work) {
    if (typeof w.date !== "string") continue;
    byDate.set(w.date, { minutes: Math.max(0, Math.round(num(w.minutes_worked))), sessions: Math.max(0, Math.round(num(w.sessions))) });
  }

  // Série : jours d'affilée avec au moins une session ; aujourd'hui peut être vide.
  let streak = 0;
  for (let i = 0; i < 366; i++) {
    if ((byDate.get(shiftDate(today, -i))?.sessions ?? 0) > 0) streak++;
    else if (i > 0) break;
  }

  const week = Array.from({ length: 7 }, (_, i) => {
    const date = shiftDate(today, i - 6);
    return { date, minutes: byDate.get(date)?.minutes ?? 0 };
  });

  const devices = [...input.devices].sort((a, b) => num(b.last_seen) - num(a.last_seen));

  const live = devices
    .filter((d) => liveSession(d, now))
    .sort((a, b) => num(b.session_started_at) - num(a.session_started_at))[0];

  const session: StatusFeed["session"] = live
    ? {
        active: live.session_running !== false,
        device: text(live.label, 60) ?? "Appareil",
        kind: kindOf(live.kind),
        mode: modeOf(live.session_mode),
        startedAt: iso(num(live.session_started_at)),
        endsAt: iso(num(live.session_ends_at)),
        activity: text(live.activity, 120),
      }
    : null;

  return {
    v: STATUS_FEED_VERSION,
    now: new Date(now).toISOString(),
    session,
    devices: devices.slice(0, MAX_DEVICES).map((d) => ({
      label: text(d.label, 60) ?? "Appareil",
      kind: kindOf(d.kind),
      lastSeen: iso(num(d.last_seen)),
      inSession: liveSession(d, now),
      isNew: num(d.first_seen) > 0 && now - num(d.first_seen) < NEW_DEVICE_MS,
    })),
    today: {
      date: today,
      minutes: byDate.get(today)?.minutes ?? 0,
      sessions: byDate.get(today)?.sessions ?? 0,
      goal: goalOf(input.goal),
      streak,
    },
    week,
    routines: routinesOf(input.routines, origin),
  };
}
