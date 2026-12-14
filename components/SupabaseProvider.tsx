"use client";

/**
 * SupabaseProvider — charge les données Supabase dans Zustand au login.
 *
 * Règles :
 * - setupSync ne tourne qu'UNE seule fois par userId (module-level guard).
 * - Le merge préserve les items ajoutés localement pendant que le fetch tourne.
 * - Les écritures DB se font directement dans les actions store, pas ici.
 */

import { useEffect } from "react";
import { supabase } from "@/lib/supabase";
import { setCurrentUserId, setSyncedUserId } from "@/lib/authState";
import { fetchCustomVideos, fetchTodos, fetchWorkSessions, fetchPlaylists, fetchProfile, fetchPlanBlocks, upsertPlanBlock, fetchProjects, upsertProject, fetchLocalPlaylists, upsertLocalPlaylist } from "@/lib/db";
import { useLocalPlaylistStore } from "@/store/localPlaylistStore";
import { applyRemoteState, resetPersonalStores } from "@/lib/stateSync";
import { usePlanStore } from "@/store/planStore";
import { useProjectStore } from "@/store/projectStore";
import { useSessionStore } from "@/store/sessionStore";
import { usePlaylistStore } from "@/store/playlistStore";
import { useStatsStore } from "@/store/statsStore";
import { useProfileStore, resolvedProfile } from "@/store/profileStore";
import { initFriends, teardownFriends } from "@/store/friendsStore";
import { useSpotifyStore } from "@/store/spotifyStore";
import { useTwitchStore } from "@/store/twitchStore";
import { usePrefsStore } from "@/store/prefsStore";
import { useAgendaStore } from "@/store/agendaStore";

// Guard module-level : évite de ré-écraser le state si l'event auth refire
// (React Strict Mode double-mount, token refresh, etc.)
let syncedUserId: string | null = null;

// Propriétaire des données locales sur CE navigateur. Sert à détecter un
// changement de compte pour purger le localStorage avant de merger le distant.
const DATA_OWNER_KEY = "focusflow-data-owner";

/**
 * Changement de compte sur ce navigateur → on VIDE tous les stores synchronisés
 * (leurs données `focusflow-*` en localStorage) AVANT de fetcher/merger le
 * distant. Sinon le compte B hérite des stats/playlists/vidéos/… du compte A
 * (le merge `Math.max`/union par id conserverait les données locales de A).
 * Ne réinitialise QUE sur un vrai changement de propriétaire : une 1ʳᵉ connexion
 * (aucun propriétaire enregistré) conserve les données locales anonymes → elles
 * rejoignent le compte (comportement local-first voulu). Les setState ci-dessous
 * n'écrivent RIEN en base (pas d'appel aux actions de sync).
 */
function resetLocalDataIfAccountChanged(userId: string): boolean {
  let changed = false;
  try {
    const prev = localStorage.getItem(DATA_OWNER_KEY);
    changed = !!prev && prev !== userId;
    if (changed) {
      useStatsStore.setState({ days: {} });
      useProjectStore.setState({ projects: [], activeProjectId: null });
      useSessionStore.setState({ customVideos: [], todos: [], selectedPlaylistId: null, playQueue: false });
      usePlaylistStore.setState({ playlists: [] });
      useLocalPlaylistStore.setState({ playlists: [] });
      usePlanStore.setState({ blocks: [] });
      resetPersonalStores();
      // L'agenda privé du compte précédent : ni son adresse, ni ses événements.
      usePrefsStore.setState({ icalUrl: null });
      useAgendaStore.getState().clear();
      teardownFriends(); // coupe les subscriptions/Realtime du compte précédent
    }
    localStorage.setItem(DATA_OWNER_KEY, userId);
  } catch { /* localStorage indisponible */ }
  return changed;
}

export default function SupabaseProvider({ children }: { children: React.ReactNode }) {
  useEffect(() => {
    if (!supabase) return;

    const setupSync = async (userId: string, user: { email?: string; user_metadata?: Record<string, string> }) => {
      // Ne syncer qu'une seule fois par utilisateur par session browser
      if (syncedUserId === userId) return;
      syncedUserId = userId;

      // AVANT tout merge : purge le localStorage si un autre compte l'a rempli.
      resetLocalDataIfAccountChanged(userId);

      // Clear Spotify / Twitch if they were connected by a different user
      const spotify = useSpotifyStore.getState();
      if (spotify.supabaseUserId !== null && spotify.supabaseUserId !== userId) {
        spotify.clearAuth();
      }
      useSpotifyStore.getState().setOwner(userId);

      const twitch = useTwitchStore.getState();
      if (twitch.supabaseUserId !== null && twitch.supabaseUserId !== userId) {
        twitch.clearAuth();
      }
      useTwitchStore.getState().setOwner(userId);

      // Populate Google profile immediately (no DB wait needed)
      useProfileStore.getState().setGoogleProfile(
        user.user_metadata?.full_name ?? user.user_metadata?.name ?? null,
        user.user_metadata?.avatar_url ?? null,
        user.email ?? null,
      );

      const [remoteVideos, remoteTodos, remoteSessions, remotePlaylists, remoteProfile, remoteBlocks, remoteProjects] = await Promise.all([
        fetchCustomVideos(userId),
        fetchTodos(userId),
        fetchWorkSessions(userId),
        fetchPlaylists(userId),
        fetchProfile(userId),
        fetchPlanBlocks(userId),
        fetchProjects(userId),
      ]);

      // Load custom profile overrides
      if (remoteProfile) {
        useProfileStore.getState().setCustomProfile(remoteProfile.displayName, remoteProfile.avatarData);
      }

      // Merge custom videos : remote wins pour les conflits d'id,
      // mais on conserve les items ajoutés localement pendant le fetch.
      useSessionStore.setState((s) => {
        const remoteIds = new Set(remoteVideos.map((v) => v.id));
        const localOnly = s.customVideos.filter((v) => !remoteIds.has(v.id));
        return { customVideos: [...remoteVideos, ...localOnly] };
      });

      // Merge todos : remote wins, on conserve les todos locaux non encore en DB.
      useSessionStore.setState((s) => {
        const remoteIds = new Set(remoteTodos.map((t) => t.id));
        const localOnly = s.todos.filter((t) => !remoteIds.has(t.id));
        return { todos: [...remoteTodos, ...localOnly] };
      });

      // Stats : prend le max par jour (l'activité locale avant login compte).
      useStatsStore.setState((s) => {
        const merged = { ...s.days };
        for (const [date, remote] of Object.entries(remoteSessions)) {
          const local = merged[date];
          merged[date] = {
            date,
            sessions: Math.max(remote.sessions, local?.sessions ?? 0),
            minutesWorked: Math.max(remote.minutesWorked, local?.minutesWorked ?? 0),
          };
        }
        return { days: merged };
      });

      // Merge plan blocks : remote wins, on conserve les blocs locaux non encore en DB
      // ET on les pousse vers Supabase (sinon le flux calendrier ne les voit jamais).
      usePlanStore.setState((s) => {
        const remoteIds = new Set(remoteBlocks.map((b) => b.id));
        const localOnly = s.blocks.filter((b) => !remoteIds.has(b.id));
        for (const b of localOnly) upsertPlanBlock(userId, b);
        return { blocks: [...remoteBlocks, ...localOnly] };
      });

      // Merge playlists : idem.
      usePlaylistStore.setState((s) => {
        const remoteIds = new Set(remotePlaylists.map((p) => p.id));
        const localOnly = s.playlists.filter((p) => !remoteIds.has(p.id));
        return { playlists: [...remotePlaylists, ...localOnly] };
      });

      // Merge projets : remote wins, on conserve et pousse les locaux non en DB.
      useProjectStore.setState((s) => {
        const remoteIds = new Set(remoteProjects.map((p) => p.id));
        const localOnly = s.projects.filter((p) => !remoteIds.has(p.id));
        for (const p of localOnly) upsertProject(userId, p);
        return { projects: [...remoteProjects, ...localOnly] };
      });

      // Merge playlists locales : la plus récemment modifiée gagne par id,
      // on conserve et pousse les locales inconnues du remote.
      const remoteLocalPlaylists = await fetchLocalPlaylists(userId);
      useLocalPlaylistStore.setState((s) => {
        const remoteById = new Map(remoteLocalPlaylists.map((p) => [p.id, p]));
        const merged = s.playlists.map((local) => {
          const remote = remoteById.get(local.id);
          if (!remote) { upsertLocalPlaylist(userId, local); return local; }
          remoteById.delete(local.id);
          return remote.updatedAt >= local.updatedAt ? remote : local;
        });
        return { playlists: [...merged, ...remoteById.values()] };
      });

      // Petits stores (routines, journal, objectif, historique, distractions,
      // succès, sprint) : table KV user_state + subscriptions de push.
      await applyRemoteState(userId);
      setSyncedUserId(userId);

      // Système d'amis (online-only) : identité publique + publication des
      // agrégats + écoute Realtime. Après applyRemoteState pour que les stats
      // mergées soient publiées. Nom/avatar depuis le profil résolu.
      const prof = resolvedProfile(useProfileStore.getState());
      initFriends(prof.displayName, prof.avatarUrl);
    };

    const { data: { subscription } } = supabase.auth.onAuthStateChange(async (event, session) => {
      if ((event === "INITIAL_SESSION" || event === "SIGNED_IN") && session?.user) {
        setCurrentUserId(session.user.id);
        await setupSync(session.user.id, session.user);
      } else if (event === "SIGNED_OUT") {
        syncedUserId = null;
        setCurrentUserId(null);
        setSyncedUserId(null);
        useProfileStore.getState().clear();
        teardownFriends();
      }
    });

    return () => { subscription.unsubscribe(); };
  }, []);

  return <>{children}</>;
}
