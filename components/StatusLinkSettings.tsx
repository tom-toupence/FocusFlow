"use client";

// Profil, section « Widget iPhone » : un lien secret en lecture seule
// (/api/status/<jeton>) que les widgets lisent. Créer, copier, régénérer
// (l'ancien cesse de marcher), retirer. Avec un compte seulement.
import { useEffect, useState } from "react";
import { supabase } from "@/lib/supabase";
import { getCurrentUserId } from "@/lib/authState";
import { createStatusFeed, deleteStatusFeed, fetchStatusFeed } from "@/lib/db";
import { DEFAULT_TIME_ZONE } from "@/lib/statusFeed";
import { agoLabel } from "@/lib/device";
import { cn } from "@/lib/utils";

function statusUrl(token: string): string {
  let tz = DEFAULT_TIME_ZONE;
  try { tz = Intl.DateTimeFormat().resolvedOptions().timeZone || DEFAULT_TIME_ZONE; } catch { /* défaut */ }
  const query = tz === DEFAULT_TIME_ZONE ? "" : `?tz=${encodeURIComponent(tz)}`;
  return `${window.location.origin}/api/status/${token}${query}`;
}

export default function StatusLinkSettings() {
  const [mounted, setMounted] = useState(false);
  const [token, setToken] = useState<string | null | undefined>(undefined);
  const [lastReadAt, setLastReadAt] = useState<number | null>(null);
  const [now, setNow] = useState(0);
  const [busy, setBusy] = useState(false);
  const [message, setMessage] = useState<{ ok: boolean; text: string } | null>(null);

  useEffect(() => {
    setMounted(true); // eslint-disable-line react-hooks/set-state-in-effect
    const uid = getCurrentUserId();
    if (!supabase || !uid) return;
    let alive = true;
    fetchStatusFeed(uid).then((f) => {
      if (!alive) return;
      setToken(f?.token ?? null);
      setLastReadAt(f?.lastReadAt ?? null);
      setNow(Date.now());
    });
    return () => { alive = false; };
  }, []);

  if (!mounted) return null;

  const header = <p className="text-[10px] font-semibold text-foreground/30 uppercase tracking-wider px-1">Widget iPhone</p>;
  const uid = getCurrentUserId();

  if (!supabase || !uid) {
    return (
      <div className="p-3 pt-0 space-y-2" data-testid="status-link-settings">
        {header}
        <div className="rounded-xl p-3 bg-foreground/[0.03] border border-foreground/[0.06]">
          <p className="text-[11px] text-foreground/45 leading-relaxed">Avec un compte, tu pourras créer un lien de statut pour tes widgets.</p>
        </div>
      </div>
    );
  }

  // Le jeton est tiré par le serveur (create_status_feed) : le client ne l'écrit jamais.
  const create = async (regenerate: boolean) => {
    setBusy(true);
    setMessage(null);
    const t = await createStatusFeed();
    setBusy(false);
    if (t) {
      setToken(t);
      setLastReadAt(null);
      setMessage({ ok: true, text: regenerate ? "Nouveau lien créé. L'ancien ne marche plus." : "Lien créé." });
    } else {
      setMessage({ ok: false, text: "Le lien n'a pas pu être créé. Réessaie." });
    }
  };

  const remove = async () => {
    setBusy(true);
    setMessage(null);
    const ok = await deleteStatusFeed(uid);
    setBusy(false);
    if (ok) {
      setToken(null);
      setMessage({ ok: true, text: "Lien retiré. Il ne marche plus." });
    } else {
      setMessage({ ok: false, text: "Le lien n'a pas pu être retiré. Réessaie." });
    }
  };

  const copy = async () => {
    if (!token) return;
    try {
      await navigator.clipboard.writeText(statusUrl(token));
      setMessage({ ok: true, text: "Lien copié." });
    } catch {
      setMessage({ ok: false, text: "Copie impossible. Sélectionne le lien à la main." });
    }
  };

  const btn = "flex-1 py-1.5 rounded-lg bg-foreground/10 hover:bg-foreground/15 text-foreground/70 hover:text-foreground text-xs font-medium transition-all disabled:opacity-40";

  return (
    <div className="p-3 pt-0 space-y-2" data-testid="status-link-settings">
      {header}
      <div className="rounded-xl p-3 bg-foreground/[0.03] border border-foreground/[0.06] space-y-2.5">
        <p className="text-[11px] text-foreground/45 leading-relaxed">
          Le lien montre ta session en cours, tes appareils, tes minutes du jour et tes routines. Il ne permet rien d&apos;autre.
        </p>

        {token === undefined ? (
          <p className="text-[11px] text-foreground/40">Chargement…</p>
        ) : token === null ? (
          <button onClick={() => create(false)} disabled={busy} className={cn(btn, "w-full")}>
            {busy ? "Création…" : "Créer le lien de statut"}
          </button>
        ) : (
          <>
            <input
              readOnly
              value={statusUrl(token)}
              onFocus={(e) => e.currentTarget.select()}
              aria-label="Lien de statut"
              className="w-full font-mono text-[11px] bg-foreground/[0.06] border border-foreground/15 rounded-lg px-2 py-1.5 text-foreground/75 focus:outline-none focus:border-foreground/40"
            />
            <p className="text-[11px] text-foreground/45" data-testid="status-last-read">
              {lastReadAt ? `Dernière lecture ${agoLabel(lastReadAt, now)}.` : "Pas encore lu."}
            </p>
            <div className="flex gap-2">
              <button onClick={copy} disabled={busy} className={btn}>Copier</button>
              <button onClick={() => create(true)} disabled={busy} className={btn}>Régénérer</button>
              <button
                onClick={remove}
                disabled={busy}
                className="flex-1 py-1.5 rounded-lg border border-foreground/[0.08] text-foreground/45 hover:text-red-400 hover:border-red-400/30 text-xs transition-all disabled:opacity-40"
              >
                Retirer
              </button>
            </div>
          </>
        )}

        {message && (
          <p role="status" className={cn("text-[11px] leading-relaxed", message.ok ? "text-foreground/60" : "text-red-400")}>
            {message.text}
          </p>
        )}
        <p className="text-[10px] text-foreground/35 leading-relaxed">
          Garde-le pour toi : qui a le lien voit ces informations. Il figure aussi dans les réglages du widget
          et dans les journaux de l&apos;hébergeur. Régénère-le en cas de doute.
        </p>
      </div>
    </div>
  );
}
