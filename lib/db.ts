/**
 * Database helpers — all operations are no-ops when Supabase is not configured.
 * Stores call these functions; they fall through silently in localStorage-only mode.
 */

import { supabase, rpcKeepalive } from "./supabase";
import type { Video } from "@/data/videos";
import type { Todo } from "@/store/sessionStore";
import type { SavedPlaylist } from "@/store/playlistStore";
import type { FocusBlock } from "@/store/planStore";
import type { Project } from "@/store/projectStore";
import type { LocalPlaylist } from "@/store/localPlaylistStore";

// ─── Custom Videos ────────────────────────────────────────────────────────────

export async function fetchCustomVideos(userId: string): Promise<Video[]> {
  if (!supabase) return [];
  const { data, error } = await supabase
    .from("custom_videos")
    .select("*")
    .eq("user_id", userId)
    .order("created_at");
  if (error) { console.error("[db] fetchCustomVideos:", error.message); return []; }
  return (data ?? []).map((r) => ({
    id: r.id,
    title: r.title,
    channel: r.channel,
    youtubeId: r.youtube_id,
    mood: r.mood,
    color: r.color,
    custom: true,
  }));
}

export async function upsertCustomVideo(userId: string, video: Video): Promise<void> {
  if (!supabase) return;
  const { error } = await supabase.from("custom_videos").upsert({
    id: video.id,
    user_id: userId,
    title: video.title,
    channel: video.channel,
    youtube_id: video.youtubeId,
    mood: video.mood,
    color: video.color,
  });
  if (error) console.error("[db] upsertCustomVideo:", error.message);
}

export async function deleteCustomVideo(userId: string, videoId: string): Promise<void> {
  if (!supabase) return;
  await supabase.from("custom_videos").delete().eq("id", videoId).eq("user_id", userId);
}

// ─── Todos ────────────────────────────────────────────────────────────────────

export async function fetchTodos(userId: string): Promise<Todo[]> {
  if (!supabase) return [];
  const { data, error } = await supabase
    .from("todos")
    .select("*")
    .eq("user_id", userId)
    .order("created_at");
  if (error) { console.error("[db] fetchTodos:", error.message); return []; }
  return (data ?? []).map((r) => ({
    id: r.id,
    text: r.text,
    status: (r.status ?? (r.done ? "done" : "todo")) as "todo" | "in-progress" | "done",
    completedAt: r.completed_at ?? undefined,
    priority: (r.priority ?? "normal") as "urgent" | "normal" | "low",
    dueDate: r.due_date ?? undefined,
    pomodoroEstimate: r.pomodoro_estimate ?? 1,
    pomodorosUsed: r.pomodoros_used ?? 0,
    createdAt: r.created_at_local ?? undefined,
  }));
}

export async function upsertTodo(userId: string, todo: Todo): Promise<void> {
  if (!supabase) return;
  const { error } = await supabase.from("todos").upsert({
    id: todo.id,
    user_id: userId,
    text: todo.text,
    done: todo.status === "done",
    status: todo.status,
    completed_at: todo.completedAt ?? null,
    priority: todo.priority ?? "normal",
    due_date: todo.dueDate ?? null,
    pomodoro_estimate: todo.pomodoroEstimate ?? 1,
    pomodoros_used: todo.pomodorosUsed ?? 0,
    created_at_local: todo.createdAt ?? null,
  });
  if (error) console.error("[db] upsertTodo:", error.message);
}

export async function deleteTodo(userId: string, todoId: string): Promise<void> {
  if (!supabase) return;
  await supabase.from("todos").delete().eq("id", todoId).eq("user_id", userId);
}

// ─── User Playlists ───────────────────────────────────────────────────────────

export async function fetchPlaylists(userId: string): Promise<SavedPlaylist[]> {
  if (!supabase) return [];
  const { data, error } = await supabase
    .from("user_playlists")
    .select("*")
    .eq("user_id", userId)
    .order("created_at");
  if (error) { console.error("[db] fetchPlaylists:", error.message); return []; }
  return (data ?? []).map((r) => ({
    id: r.id,
    playlistId: r.playlist_id,
    startVideoId: r.start_video_id ?? undefined,
    title: r.title,
    channelName: r.channel_name ?? undefined,
    thumbnailUrl: r.thumbnail_url ?? undefined,
    extraVideos: Array.isArray(r.extra_videos) ? r.extra_videos : undefined,
  }));
}

export async function upsertPlaylist(userId: string, playlist: SavedPlaylist): Promise<void> {
  if (!supabase) return;
  const { error } = await supabase.from("user_playlists").upsert({
    id: playlist.id,
    user_id: userId,
    playlist_id: playlist.playlistId,
    start_video_id: playlist.startVideoId ?? null,
    title: playlist.title,
    channel_name: playlist.channelName ?? null,
    thumbnail_url: playlist.thumbnailUrl ?? null,
    // Nécessite la colonne jsonb `extra_videos` (voir SQL dans CLAUDE.md) ;
    // sans elle l'upsert échoue → log seulement, le local reste la source.
    extra_videos: playlist.extraVideos ?? [],
  });
  if (error) console.error("[db] upsertPlaylist:", error.message);
}

export async function deletePlaylist(userId: string, playlistId: string): Promise<void> {
  if (!supabase) return;
  await supabase.from("user_playlists").delete().eq("id", playlistId).eq("user_id", userId);
}

// ─── Projects ─────────────────────────────────────────────────────────────────

export async function fetchProjects(userId: string): Promise<Project[]> {
  if (!supabase) return [];
  const { data, error } = await supabase
    .from("projects")
    .select("*")
    .eq("user_id", userId)
    .order("created_at");
  if (error) { console.error("[db] fetchProjects:", error.message); return []; }
  return (data ?? []).map((r) => ({
    id: r.id,
    name: r.name,
    color: r.color,
    deadline: r.deadline ?? null,
    pomodoroBudget: r.pomodoro_budget ?? 0,
    pomodorosDone: r.pomodoros_done ?? 0,
    createdAt: r.created_at_local ?? "",
  }));
}

export async function upsertProject(userId: string, p: Project): Promise<void> {
  if (!supabase) return;
  const { error } = await supabase.from("projects").upsert({
    id: p.id,
    user_id: userId,
    name: p.name,
    color: p.color,
    deadline: p.deadline,
    pomodoro_budget: p.pomodoroBudget,
    pomodoros_done: p.pomodorosDone,
    created_at_local: p.createdAt,
  });
  if (error) console.error("[db] upsertProject:", error.message);
}

export async function deleteProject(userId: string, projectId: string): Promise<void> {
  if (!supabase) return;
  await supabase.from("projects").delete().eq("id", projectId).eq("user_id", userId);
}

// ─── Playlists locales (créées dans l'app) ────────────────────────────────────

export async function fetchLocalPlaylists(userId: string): Promise<LocalPlaylist[]> {
  if (!supabase) return [];
  const { data, error } = await supabase
    .from("local_playlists")
    .select("*")
    .eq("user_id", userId)
    .order("created_at");
  if (error) { console.error("[db] fetchLocalPlaylists:", error.message); return []; }
  return (data ?? []).map((r) => ({
    id: r.id,
    name: r.name,
    tracks: Array.isArray(r.tracks) ? r.tracks : [],
    createdAt: Number(r.created_at) || 0,
    updatedAt: Number(r.updated_at) || 0,
  }));
}

export async function upsertLocalPlaylist(userId: string, p: LocalPlaylist): Promise<void> {
  if (!supabase) return;
  const { error } = await supabase.from("local_playlists").upsert({
    id: p.id,
    user_id: userId,
    name: p.name,
    tracks: p.tracks,
    created_at: p.createdAt,
    updated_at: p.updatedAt,
  });
  if (error) console.error("[db] upsertLocalPlaylist:", error.message);
}

export async function deleteLocalPlaylist(userId: string, playlistId: string): Promise<void> {
  if (!supabase) return;
  await supabase.from("local_playlists").delete().eq("id", playlistId).eq("user_id", userId);
}

// ─── User state (KV jsonb pour les petits stores) ─────────────────────────────
// Une seule table pour synchroniser routines, journal, objectif, historique de
// lecture, distractions, succès, sprint — merge par type côté client (stateSync).

export async function fetchUserState(userId: string): Promise<Record<string, { value: unknown; updatedAt: number }>> {
  if (!supabase) return {};
  const { data, error } = await supabase
    .from("user_state")
    .select("key, value, updated_at")
    .eq("user_id", userId);
  if (error) { console.error("[db] fetchUserState:", error.message); return {}; }
  const result: Record<string, { value: unknown; updatedAt: number }> = {};
  for (const r of data ?? []) {
    result[r.key] = { value: r.value, updatedAt: Number(r.updated_at) || 0 };
  }
  return result;
}

export async function upsertUserState(userId: string, key: string, value: unknown): Promise<void> {
  if (!supabase) return;
  const { error } = await supabase.from("user_state").upsert(
    { user_id: userId, key, value, updated_at: Date.now() },
    { onConflict: "user_id,key" }
  );
  if (error) console.error("[db] upsertUserState:", error.message);
}

// ─── User Profile ─────────────────────────────────────────────────────────────

export interface DbProfile {
  displayName: string | null;
  avatarData: string | null;
}

export async function fetchProfile(userId: string): Promise<DbProfile | null> {
  if (!supabase) return null;
  const { data, error } = await supabase
    .from("profiles")
    .select("display_name, avatar_data")
    .eq("id", userId)
    .single();
  if (error) return null; // row may not exist yet
  return { displayName: data.display_name ?? null, avatarData: data.avatar_data ?? null };
}

export async function upsertProfile(userId: string, profile: DbProfile): Promise<void> {
  if (!supabase) return;
  const { error } = await supabase.from("profiles").upsert({
    id: userId,
    display_name: profile.displayName,
    avatar_data: profile.avatarData,
    updated_at: new Date().toISOString(),
  });
  if (error) console.error("[db] upsertProfile:", error.message);
}

// ─── Plan Blocks (weekly planning / calendar feed) ────────────────────────────

export async function fetchPlanBlocks(userId: string): Promise<FocusBlock[]> {
  if (!supabase) return [];
  const { data, error } = await supabase
    .from("plan_blocks")
    .select("*")
    .eq("user_id", userId)
    .order("date");
  if (error) { console.error("[db] fetchPlanBlocks:", error.message); return []; }
  return (data ?? []).map((r) => ({
    id: r.id,
    date: r.date,
    startMin: r.start_min,
    durationMin: r.duration_min,
    label: r.label ?? "",
    done: r.done ?? false,
  }));
}

export async function upsertPlanBlock(userId: string, block: FocusBlock): Promise<void> {
  if (!supabase) return;
  const { error } = await supabase.from("plan_blocks").upsert({
    id: block.id,
    user_id: userId,
    date: block.date,
    start_min: block.startMin,
    duration_min: block.durationMin,
    label: block.label,
    done: block.done,
  });
  if (error) console.error("[db] upsertPlanBlock:", error.message);
}

export async function deletePlanBlock(userId: string, blockId: string): Promise<void> {
  if (!supabase) return;
  await supabase.from("plan_blocks").delete().eq("id", blockId).eq("user_id", userId);
}

// ─── Calendar feed token ──────────────────────────────────────────────────────

/** Returns the user's secret calendar feed token, creating it on first use. */
export async function getOrCreateCalendarToken(userId: string): Promise<string | null> {
  if (!supabase) return null;
  const { data } = await supabase
    .from("calendar_feeds")
    .select("token")
    .eq("user_id", userId)
    .single();
  if (data?.token) return data.token;
  const token = crypto.randomUUID().replace(/-/g, "");
  const { error } = await supabase.from("calendar_feeds").insert({ token, user_id: userId });
  if (error) { console.error("[db] getOrCreateCalendarToken:", error.message); return null; }
  return token;
}

// ─── Work Sessions (stats) ────────────────────────────────────────────────────

export async function fetchWorkSessions(userId: string): Promise<Record<string, { sessions: number; minutesWorked: number }>> {
  if (!supabase) return {};
  const { data, error } = await supabase
    .from("work_sessions")
    .select("date, sessions, minutes_worked")
    .eq("user_id", userId);
  if (error) { console.error("[db] fetchWorkSessions:", error.message); return {}; }
  const result: Record<string, { sessions: number; minutesWorked: number }> = {};
  for (const r of data ?? []) {
    result[r.date] = { sessions: r.sessions, minutesWorked: r.minutes_worked };
  }
  return result;
}

export async function upsertWorkSession(
  userId: string,
  date: string,
  sessions: number,
  minutesWorked: number
): Promise<void> {
  if (!supabase) return;
  await supabase.from("work_sessions").upsert(
    { user_id: userId, date, sessions, minutes_worked: minutesWorked },
    { onConflict: "user_id,date" }
  );
}

// ─── Appareils connectés ──────────────────────────────────────────────────────
// Lecture : select de ses lignes (RLS). Écritures : RPC SECURITY DEFINER
// seulement (voir supabase/schema.sql), horodatées par le serveur.

export interface UserDevice {
  deviceId: string;
  label: string;
  kind: "phone" | "tablet" | "desktop";
  firstSeen: number;
  lastSeen: number;
  inSession: boolean;
  sessionRunning: boolean;
  sessionHeartbeat: number;
  sessionStartedAt: number | null;
  sessionEndsAt: number | null;
  sessionMode: string | null;
  activity: string | null;
}

function deviceFromRow(r: Record<string, unknown>): UserDevice {
  const n = (v: unknown) => (v == null ? null : Number(v) || null);
  const kind = r.kind === "phone" || r.kind === "tablet" ? r.kind : "desktop";
  return {
    deviceId: String(r.device_id ?? ""),
    label: typeof r.label === "string" && r.label ? r.label : "Appareil",
    kind,
    firstSeen: Number(r.first_seen) || 0,
    lastSeen: Number(r.last_seen) || 0,
    inSession: !!r.in_session,
    sessionRunning: !!r.session_running,
    sessionHeartbeat: Number(r.session_heartbeat) || 0,
    sessionStartedAt: n(r.session_started_at),
    sessionEndsAt: n(r.session_ends_at),
    sessionMode: typeof r.session_mode === "string" ? r.session_mode : null,
    activity: typeof r.activity === "string" ? r.activity : null,
  };
}

export async function fetchMyDevices(userId: string): Promise<UserDevice[]> {
  if (!supabase) return [];
  const { data, error } = await supabase
    .from("user_devices")
    .select("device_id, label, kind, first_seen, last_seen, in_session, session_running, session_heartbeat, session_started_at, session_ends_at, session_mode, activity")
    .eq("user_id", userId)
    .order("last_seen", { ascending: false })
    .limit(50);
  if (error) { console.error("[db] fetchMyDevices:", error.message); return []; }
  return (data ?? []).map(deviceFromRow);
}

export interface DeviceIdentity { deviceId: string; label: string; kind: string }

export interface DeviceSessionState {
  inSession: boolean;
  running?: boolean;
  startedAt?: number | null;
  endsAt?: number | null;
  mode?: string | null;
  activity?: string | null;
}

/** Battement de cet appareil (last_seen ; crée la ligne la première fois). */
export async function touchMyDevice(device: DeviceIdentity): Promise<void> {
  if (!supabase) return;
  const { error } = await supabase.rpc("touch_device", { p_device_id: device.deviceId, p_label: device.label, p_kind: device.kind });
  if (error) console.error("[db] touchMyDevice:", error.message);
}

function sessionArgs(device: DeviceIdentity, s: DeviceSessionState) {
  return {
    p_device_id: device.deviceId,
    p_label: device.label,
    p_kind: device.kind,
    p_in_session: s.inSession,
    p_running: s.inSession ? !!s.running : false,
    p_started_at: s.inSession ? s.startedAt ?? null : null,
    p_ends_at: s.inSession ? s.endsAt ?? null : null,
    p_mode: s.inSession ? s.mode ?? null : null,
    p_activity: s.inSession && s.activity ? s.activity.slice(0, 120) : null,
  };
}

/** Session de cet appareil (et son battement) ; inSession:false l'efface. */
export async function setMyDeviceSession(device: DeviceIdentity, state: DeviceSessionState): Promise<void> {
  if (!supabase) return;
  const { error } = await supabase.rpc("set_device_session", sessionArgs(device, state));
  if (error) console.error("[db] setMyDeviceSession:", error.message);
}

/** Efface la session pendant un pagehide : l'envoi survit à la fermeture de l'onglet. */
export function endMyDeviceSessionOnExit(device: DeviceIdentity): void {
  rpcKeepalive("set_device_session", sessionArgs(device, { inSession: false }));
}

/** Retire la ligne de cet appareil (déconnexion). */
export async function forgetThisDevice(deviceId: string): Promise<void> {
  if (!supabase) return;
  const { error } = await supabase.rpc("forget_this_device", { p_device_id: deviceId });
  if (error) console.error("[db] forgetThisDevice:", error.message);
}

/**
 * Retire les lignes des autres appareils. Le serveur refuse tant qu'une autre
 * session du compte est ouverte : à appeler après un signOut scope others réussi.
 */
export async function forgetOtherDevices(keepDeviceId: string): Promise<boolean> {
  if (!supabase) return false;
  const { error } = await supabase.rpc("forget_other_devices", { p_keep_device_id: keepDeviceId });
  if (error) { console.error("[db] forgetOtherDevices:", error.message); return false; }
  return true;
}

export interface DeviceEvent {
  id: number;
  deviceId: string;
  kind: "new" | "session";
  label: string;
  sessionStartedAt: number | null;
}

/**
 * Événements de mes appareils en direct (« new », « session ») : seule table
 * diffusée en Realtime, les battements n'y passent pas.
 */
export function subscribeDeviceEvents(
  userId: string,
  onEvent: (e: DeviceEvent) => void,
  /** Un nom de canal par abonné (alertes, liste du profil). */
  tag = "alerts",
): () => void {
  if (!supabase) return () => {};
  const client = supabase;
  const channel = client
    .channel(`device-events-${tag}-${userId}`)
    .on(
      "postgres_changes",
      { event: "INSERT", schema: "public", table: "device_events", filter: `user_id=eq.${userId}` },
      (payload) => {
        const r = payload.new as Record<string, unknown>;
        if (r.kind !== "new" && r.kind !== "session") return;
        onEvent({
          id: Number(r.id) || 0,
          deviceId: String(r.device_id ?? ""),
          kind: r.kind,
          label: typeof r.label === "string" && r.label ? r.label : "Appareil",
          sessionStartedAt: r.session_started_at == null ? null : Number(r.session_started_at) || null,
        });
      },
    )
    .subscribe();
  return () => { void client.removeChannel(channel); };
}

// ─── Lien de statut (widgets) ─────────────────────────────────────────────────

export interface StatusFeedInfo { token: string; lastReadAt: number | null }

/** Lien actuel (jeton + dernière lecture), ou null s'il n'existe pas. */
export async function fetchStatusFeed(userId: string): Promise<StatusFeedInfo | null> {
  if (!supabase) return null;
  const { data, error } = await supabase
    .from("status_feeds")
    .select("token, last_read_at")
    .eq("user_id", userId)
    .maybeSingle();
  if (error) { console.error("[db] fetchStatusFeed:", error.message); return null; }
  if (!data?.token) return null;
  const read = data.last_read_at ? Date.parse(data.last_read_at as string) : NaN;
  return { token: data.token as string, lastReadAt: Number.isFinite(read) ? read : null };
}

/** Crée ou régénère le jeton CÔTÉ SERVEUR (l'ancien cesse aussitôt de marcher). */
export async function createStatusFeed(): Promise<string | null> {
  if (!supabase) return null;
  const { data, error } = await supabase.rpc("create_status_feed");
  if (error) { console.error("[db] createStatusFeed:", error.message); return null; }
  return typeof data === "string" ? data : null;
}

export async function deleteStatusFeed(userId: string): Promise<boolean> {
  if (!supabase) return false;
  const { error } = await supabase.from("status_feeds").delete().eq("user_id", userId);
  if (error) { console.error("[db] deleteStatusFeed:", error.message); return false; }
  return true;
}
