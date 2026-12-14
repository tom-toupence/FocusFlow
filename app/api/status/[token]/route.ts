import { NextRequest, NextResponse } from "next/server";
import { createClient } from "@supabase/supabase-js";
import { rateLimiter } from "@/lib/calendarImport";
import { buildStatusFeed, isStatusToken, validTimeZone, shiftDate, dateInZone } from "@/lib/statusFeed";

// Lien de statut en lecture seule, lu par les widgets iPhone (hors navigateur).
// Le jeton est un secret de 256 bits ; il est validé par sa forme AVANT toute
// requête et n'apparaît dans aucun journal. Lecture avec la clé SERVICE ROLE
// (serveur seulement), limitée aux champs de lib/statusFeed.ts : jamais les
// tâches, le journal, les projets.

export const runtime = "nodejs";
export const dynamic = "force-dynamic";

const SUPABASE_URL = process.env.NEXT_PUBLIC_SUPABASE_URL ?? "";
const SERVICE_KEY = process.env.SUPABASE_SERVICE_ROLE_KEY ?? "";

// 30 lectures par minute et par IP (mémoire, par instance) : un widget lit
// toutes les quelques minutes.
const limit = rateLimiter(30, 60_000);

// Lisible depuis n'importe quelle origine : un widget peut tourner dans une vue
// web d'une autre origine. Sans risque ajouté : il faut déjà connaître le jeton,
// et aucun cookie n'est lu (pas de credentials).
const CORS = { "Access-Control-Allow-Origin": "*" };
const NO_STORE = { "Cache-Control": "no-store", "X-Content-Type-Options": "nosniff", ...CORS };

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
  if (!SUPABASE_URL || !SERVICE_KEY) return fail(503);

  const admin = createClient(SUPABASE_URL, SERVICE_KEY, { auth: { persistSession: false } });

  const { data: feed, error: feedError } = await admin
    .from("status_feeds")
    .select("user_id")
    .eq("token", token)
    .maybeSingle();
  if (feedError) return fail(503);
  if (!feed) return fail(404);
  const userId = feed.user_id as string;

  const now = Date.now();
  const timeZone = validTimeZone(request.nextUrl.searchParams.get("tz"));
  // Assez de jours pour la semaine et une longue série, sans tout l'historique.
  const since = shiftDate(dateInZone(now, timeZone), -400);

  const [devices, work, state] = await Promise.all([
    admin
      .from("user_devices")
      .select("device_id, label, kind, first_seen, last_seen, in_session, session_running, session_started_at, session_ends_at, session_mode, activity")
      .eq("user_id", userId)
      .order("last_seen", { ascending: false })
      .limit(20),
    admin
      .from("work_sessions")
      .select("date, sessions, minutes_worked")
      .eq("user_id", userId)
      .gte("date", since),
    admin
      .from("user_state")
      .select("key, value")
      .eq("user_id", userId)
      .in("key", ["goal", "routines"]),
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
