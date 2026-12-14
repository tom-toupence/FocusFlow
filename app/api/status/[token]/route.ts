import { NextRequest, NextResponse } from "next/server";
import { createClient, type SupabaseClient } from "@supabase/supabase-js";
import { rateLimiter } from "@/lib/calendarImport";
import { buildStatusFeed, isStatusToken, validTimeZone } from "@/lib/statusFeed";

// Lien de statut en lecture seule, lu par les widgets iPhone (hors navigateur).
// Le jeton (256 bits, tiré par la base : create_status_feed) est validé par sa
// forme AVANT toute requête. Ce fichier ne le journalise jamais, mais il est
// dans l'URL : il apparaît donc dans les journaux d'accès de l'hébergeur
// (Vercel) et dans les réglages du widget. D'où « Régénérer » dans le profil.
// Lecture avec la clé SERVICE ROLE (serveur seulement), limitée aux champs de
// lib/statusFeed.ts : jamais les tâches, le journal, les projets.

export const runtime = "nodejs";
export const dynamic = "force-dynamic";

const SUPABASE_URL = process.env.NEXT_PUBLIC_SUPABASE_URL ?? "";
const SERVICE_KEY = process.env.SUPABASE_SERVICE_ROLE_KEY ?? "";

// Un client par instance (pas par requête).
const admin: SupabaseClient | null = SUPABASE_URL && SERVICE_KEY
  ? createClient(SUPABASE_URL, SERVICE_KEY, { auth: { persistSession: false, autoRefreshToken: false } })
  : null;

// 30 lectures par minute et par IP (mémoire, par instance) : un widget lit
// toutes les quelques minutes.
const limit = rateLimiter(30, 60_000);

// Lisible depuis n'importe quelle origine : un widget peut tourner dans une vue
// web d'une autre origine. Sans risque ajouté : il faut déjà connaître le jeton,
// et aucun cookie n'est lu (pas de credentials).
const CORS = { "Access-Control-Allow-Origin": "*" };
const NO_STORE = { "Cache-Control": "no-store", "X-Content-Type-Options": "nosniff", ...CORS };

/** « Dernière lecture » du profil : au plus une écriture par minute. */
const READ_MARK_MS = 60_000;

function fail(status: number) {
  // Aucun détail : un jeton inconnu ne se distingue pas d'un jeton mal formé.
  return NextResponse.json({ error: status === 404 ? "not_found" : status === 429 ? "rate_limited" : "unavailable" }, { status, headers: NO_STORE });
}

export async function GET(
  request: NextRequest,
  { params }: { params: Promise<{ token: string }> }
) {
  const ip = (request.headers.get("x-forwarded-for") ?? "").split(",")[0].trim() || request.headers.get("x-real-ip") || "inconnue";
  if (!limit(ip)) return fail(429);

  const { token } = await params;
  if (!isStatusToken(token)) return fail(404);
  if (!admin) return fail(503);

  const { data: feed, error: feedError } = await admin
    .from("status_feeds")
    .select("user_id, last_read_at")
    .eq("token", token)
    .maybeSingle();
  if (feedError) return fail(503);
  if (!feed) return fail(404);
  const userId = feed.user_id as string;

  const now = Date.now();
  const timeZone = validTimeZone(request.nextUrl.searchParams.get("tz"));

  const lastRead = feed.last_read_at ? Date.parse(feed.last_read_at as string) : 0;
  const markRead = now - (Number.isFinite(lastRead) ? lastRead : 0) >= READ_MARK_MS
    ? admin.from("status_feeds").update({ last_read_at: new Date(now).toISOString() }).eq("user_id", userId).eq("token", token)
    : null;

  const [devices, work, state] = await Promise.all([
    admin
      .from("user_devices")
      .select("device_id, label, kind, first_seen, last_seen, in_session, session_running, session_heartbeat, session_started_at, session_ends_at, session_mode, activity")
      .eq("user_id", userId)
      .order("last_seen", { ascending: false })
      .limit(20),
    // Les jours les plus récents : assez pour la semaine et une longue série.
    admin
      .from("work_sessions")
      .select("date, sessions, minutes_worked")
      .eq("user_id", userId)
      .order("date", { ascending: false })
      .limit(500),
    admin
      .from("user_state")
      .select("key, value")
      .eq("user_id", userId)
      .in("key", ["goal", "routines"]),
    markRead,
  ]);
  if (devices.error || work.error || state.error) {
    console.warn("status feed: read failure");
    return fail(503);
  }

  const kv = new Map((state.data ?? []).map((r) => [r.key as string, r.value as unknown]));
  const body = buildStatusFeed({
    now,
    timeZone,
    origin: request.nextUrl.origin,
    devices: devices.data ?? [],
    work: work.data ?? [],
    goal: kv.get("goal") ?? null,
    routines: kv.get("routines") ?? null,
  });

  return NextResponse.json(body, {
    headers: {
      "Cache-Control": "private, max-age=60",
      "X-Content-Type-Options": "nosniff",
      "Referrer-Policy": "no-referrer",
      ...CORS,
    },
  });
}
