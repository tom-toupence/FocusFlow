import { createClient, SupabaseClient, User } from "@supabase/supabase-js";

const url = process.env.NEXT_PUBLIC_SUPABASE_URL;
const key = process.env.NEXT_PUBLIC_SUPABASE_ANON_KEY;

// null = localStorage-only mode (no env vars configured)
export const supabase: SupabaseClient | null =
  url && key ? createClient(url, key) : null;

export type UserId = string;

// Jeton d'accès courant, gardé en mémoire pour les envois qui doivent partir
// pendant un pagehide (fetch keepalive, synchrone) : getSession est asynchrone.
let accessToken: string | null = null;
if (supabase && typeof window !== "undefined") {
  supabase.auth.onAuthStateChange((_event, session) => { accessToken = session?.access_token ?? null; });
}

/**
 * Appel RPC qui survit à la fermeture de l'onglet (fetch keepalive). Sans
 * Supabase ou sans session : rien. Ne lève jamais.
 */
export function rpcKeepalive(fn: string, args: Record<string, unknown>): void {
  if (!supabase || !url || !key || !accessToken) return;
  try {
    void fetch(`${url}/rest/v1/rpc/${fn}`, {
      method: "POST",
      keepalive: true,
      headers: { apikey: key, Authorization: `Bearer ${accessToken}`, "Content-Type": "application/json" },
      body: JSON.stringify(args),
    }).catch(() => {});
  } catch { /* navigateur sans keepalive : tant pis, le battement expire en 3 min */ }
}

/** Returns the current authenticated user, or null. */
export async function getUser(): Promise<User | null> {
  if (!supabase) return null;
  const { data: { user } } = await supabase.auth.getUser();
  return user ?? null;
}

/** Redirects to Google OAuth. */
export async function signInWithGoogle(): Promise<void> {
  if (!supabase) return;
  await supabase.auth.signInWithOAuth({
    provider: "google",
    options: {
      redirectTo: typeof window !== "undefined"
        ? `${window.location.origin}/auth/callback`
        : undefined,
    },
  });
}

/** Signs the user out. */
export async function signOut(): Promise<void> {
  if (!supabase) return;
  await supabase.auth.signOut();
}

/**
 * Déconnecte toutes les AUTRES sessions du compte (jetons de rafraîchissement
 * révoqués). Un jeton d'accès déjà délivré reste valable jusqu'à son expiration
 * (1 h par défaut sur Supabase) : l'effet est donc complet au plus tard dans l'heure.
 */
export async function signOutOthers(): Promise<boolean> {
  if (!supabase) return false;
  const { error } = await supabase.auth.signOut({ scope: "others" });
  if (error) { console.error("[auth] signOutOthers:", error.message); return false; }
  return true;
}

/** Id de l'utilisateur connecté (session locale relue), ou null. Sans Supabase : null. */
export async function getSignedInUserId(): Promise<string | null> {
  if (!supabase) return null;
  try {
    const { data } = await supabase.auth.getSession();
    return data.session?.user.id ?? null;
  } catch {
    return null;
  }
}
