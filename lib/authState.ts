"use client";

/**
 * Shared client-side auth state.
 * "use client" guarantees a single module instance in the browser,
 * so setCurrentUserId() in SupabaseProvider is visible to all store actions.
 */

let _userId: string | null = null;

export const setCurrentUserId = (id: string | null): void => {
  _userId = id;
};

export const getCurrentUserId = (): string | null => _userId;

// Compte dont la synchro de connexion (purge éventuelle + merge distant) est
// finie : avant, les stores locaux peuvent encore porter les données d'un autre
// compte. Posé par SupabaseProvider, lu par /go.
let _syncedUserId: string | null = null;
export const setSyncedUserId = (id: string | null): void => { _syncedUserId = id; };
export const getSyncedUserId = (): string | null => _syncedUserId;
