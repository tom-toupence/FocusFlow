"use client";

// Profil, section « Appareils connectés » : les navigateurs où ce compte est
// ouvert, celui-ci en tête, la session en cours s'il y en a une, et de quoi
// déconnecter tous les autres. Avec un compte seulement (Supabase).
import { useEffect, useState } from "react";
import { supabase, signOutOthers } from "@/lib/supabase";
import { getCurrentUserId } from "@/lib/authState";
import { deleteOtherDevices, fetchMyDevices, subscribeMyDevices, type UserDevice } from "@/lib/db";
import { agoLabel, getDeviceId, type DeviceKind } from "@/lib/device";
import { isSessionLive } from "@/lib/statusFeed";
import { cn } from "@/lib/utils";

function KindIcon({ kind }: { kind: DeviceKind }) {
  const common = { className: "w-4 h-4", viewBox: "0 0 24 24", fill: "none", stroke: "currentColor", strokeWidth: 1.6, "aria-hidden": true } as const;
  if (kind === "phone") {
    return <svg {...common}><rect x="7" y="2.5" width="10" height="19" rx="2" /><path d="M11 18.5h2" strokeLinecap="round" /></svg>;
  }
  if (kind === "tablet") {
    return <svg {...common}><rect x="4.5" y="2.5" width="15" height="19" rx="2" /><path d="M11 18.5h2" strokeLinecap="round" /></svg>;
  }
  return <svg {...common}><rect x="3" y="4" width="18" height="12" rx="1.5" /><path d="M8 20h8M12 16v4" strokeLinecap="round" /></svg>;
}

function sessionLine(d: UserDevice, now: number): string {
  if (!d.sessionRunning) return "Session en pause";
  if (d.sessionEndsAt && d.sessionEndsAt > now) {
    const min = Math.max(1, Math.ceil((d.sessionEndsAt - now) / 60_000));
    return `Session en cours, ${min} min restante${min > 1 ? "s" : ""}`;
  }
  return "Session en cours";
}

export default function DevicesSettings() {
  const [mounted, setMounted] = useState(false);
  const [devices, setDevices] = useState<UserDevice[] | null>(null);
  const [now, setNow] = useState(0);
  const [confirming, setConfirming] = useState(false);
  const [busy, setBusy] = useState(false);
  const [message, setMessage] = useState<{ ok: boolean; text: string } | null>(null);
  const [selfId, setSelfId] = useState("");

  useEffect(() => {
    setMounted(true); // eslint-disable-line react-hooks/set-state-in-effect
    setSelfId(getDeviceId());
    setNow(Date.now());
    const tick = setInterval(() => setNow(Date.now()), 30_000);
    return () => clearInterval(tick);
  }, []);

  useEffect(() => {
    const uid = getCurrentUserId();
    if (!supabase || !uid) return;
    let alive = true;
    fetchMyDevices(uid).then((list) => { if (alive) setDevices(list); });
    const stop = subscribeMyDevices(uid, (d, event) => {
      setNow(Date.now());
      setDevices((prev) => {
        const rest = (prev ?? []).filter((x) => x.deviceId !== d.deviceId);
        return event === "DELETE" ? rest : [d, ...rest];
      });
    }, "profile");
    return () => { alive = false; stop(); };
  }, []);

  if (!mounted) return null;

  const header = <p className="text-[10px] font-semibold text-foreground/30 uppercase tracking-wider px-1">Appareils connectés</p>;

  if (!supabase || !getCurrentUserId()) {
    return (
      <div className="p-3 pt-0 space-y-2" data-testid="devices-settings">
        {header}
        <div className="rounded-xl p-3 bg-foreground/[0.03] border border-foreground/[0.06]">
          <p className="text-[11px] text-foreground/45 leading-relaxed">
            Avec un compte, tu verras ici les appareils où tu es connecté.
          </p>
        </div>
      </div>
    );
  }

  // Cet appareil d'abord, puis les plus récents.
  const list = [...(devices ?? [])].sort((a, b) =>
    a.deviceId === selfId ? -1 : b.deviceId === selfId ? 1 : b.lastSeen - a.lastSeen);
  const others = list.filter((d) => d.deviceId !== selfId);

  const disconnectOthers = async () => {
    const uid = getCurrentUserId();
    if (!uid) return;
    setBusy(true);
    setMessage(null);
    const ok = await signOutOthers();
    if (ok) await deleteOtherDevices(uid, selfId);
    setBusy(false);
    setConfirming(false);
    if (ok) {
      setDevices((prev) => (prev ?? []).filter((d) => d.deviceId === selfId));
      setMessage({ ok: true, text: "Les autres appareils sont déconnectés. Sur chacun, ça prend effet au plus tard dans l'heure." });
    } else {
      setMessage({ ok: false, text: "La déconnexion n'a pas marché. Réessaie." });
    }
  };

  return (
    <div className="p-3 pt-0 space-y-2" data-testid="devices-settings">
      {header}
      <div className="rounded-xl p-3 bg-foreground/[0.03] border border-foreground/[0.06] space-y-2.5">
        {devices === null ? (
          <p className="text-[11px] text-foreground/40">Chargement…</p>
        ) : list.length === 0 ? (
          <p className="text-[11px] text-foreground/45">Aucun appareil pour l&apos;instant.</p>
        ) : (
          <ul className="space-y-2" data-testid="devices-list">
            {list.map((d) => {
              const self = d.deviceId === selfId;
              const live = isSessionLive({ inSession: d.inSession, running: d.sessionRunning, lastSeen: d.lastSeen, endsAt: d.sessionEndsAt }, now);
              return (
                <li key={d.deviceId} className="flex items-start gap-2.5">
                  <span className={cn("mt-0.5 shrink-0", live ? "text-focus" : "text-foreground/40")}><KindIcon kind={d.kind} /></span>
                  <span className="min-w-0 flex-1">
                    <span className="flex items-center gap-2">
                      <span className="text-xs text-foreground/80 truncate">{d.label}</span>
                      {self && (
                        <span className="font-mono text-[10px] uppercase tracking-[0.14em] text-foreground/35 shrink-0">Cet appareil</span>
                      )}
                    </span>
                    <span className={cn("block text-[11px] mt-0.5", live ? "text-focus" : "text-foreground/40")}>
                      {live ? sessionLine(d, now) : `Actif ${agoLabel(d.lastSeen, now)}`}
                    </span>
                  </span>
                </li>
              );
            })}
          </ul>
        )}

        {others.length > 0 && (
          confirming ? (
            <div className="flex gap-2">
              <button
                onClick={disconnectOthers}
                disabled={busy}
                className="flex-1 py-1.5 rounded-lg border border-red-400/30 text-red-400 hover:bg-red-400/10 text-xs font-medium transition-all disabled:opacity-40"
              >
                {busy ? "Déconnexion…" : "Confirmer"}
              </button>
              <button
                onClick={() => setConfirming(false)}
                disabled={busy}
                className="flex-1 py-1.5 rounded-lg bg-foreground/10 hover:bg-foreground/15 text-foreground/70 text-xs transition-all disabled:opacity-40"
              >
                Annuler
              </button>
            </div>
          ) : (
            <button
              onClick={() => { setMessage(null); setConfirming(true); }}
              className="w-full py-1.5 rounded-lg border border-foreground/[0.08] text-foreground/55 hover:text-red-400 hover:border-red-400/30 text-xs transition-all"
            >
              Déconnecter tous les autres appareils
            </button>
          )
        )}

        {message && (
          <p role="status" className={cn("text-[11px] leading-relaxed", message.ok ? "text-foreground/60" : "text-red-400")}>
            {message.text}
          </p>
        )}
        <p className="text-[10px] text-foreground/35 leading-relaxed">
          Une alerte s&apos;affiche quand une session démarre ailleurs ou qu&apos;un nouvel appareil se connecte.
        </p>
      </div>
    </div>
  );
}
