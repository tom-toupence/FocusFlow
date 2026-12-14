"use client";

// Lien de lancement (/go, widgets iPhone). Un lien peut être ouvert par
// n'importe qui (ou n'importe quelle page) : rien de destructif à l'ouverture.
// S'il y a quelque chose à perdre (session en cours, tâches faites, post-its),
// on demande « Lancer <nom> ? » et seul ce geste clôt la session. Les tâches
// faites et les post-its ne sont jamais retirés d'ici.
import { useEffect, useRef, useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { supabase, getSignedInUserId } from "@/lib/supabase";
import { getSyncedUserId } from "@/lib/authState";
import { applyRoutine } from "@/lib/routines";
import { closeActiveSession } from "@/lib/sessionEnd";
import { buildQuickContext, launchFromQuick, RELAUNCH_LAST } from "@/lib/launch";
import { resolveLaunch } from "@/lib/launchPlan";
import { useTimerStore } from "@/store/timerStore";
import { useRoutineStore, type Routine } from "@/store/routineStore";
import { useSessionStore } from "@/store/sessionStore";
import { useNotesStore } from "@/store/notesStore";

/** Propriétaire des données locales (posé par SupabaseProvider à la connexion). */
const DATA_OWNER_KEY = "focusflow-data-owner";
// Synchro du compte (purge éventuelle d'un autre compte + merge distant) : on
// l'attend avant de lire une routine locale.
const SYNC_WAIT_MS = 10_000;

type Problem = { title: string; detail?: string };
type Pending = { name: string; detail: string; run: () => void };

function waitFor(cond: () => boolean, ms: number): Promise<boolean> {
  if (cond()) return Promise.resolve(true);
  return new Promise((resolve) => {
    const start = Date.now();
    const id = setInterval(() => {
      if (cond()) { clearInterval(id); resolve(true); }
      else if (Date.now() - start >= ms) { clearInterval(id); resolve(false); }
    }, 150);
  });
}

function localOwner(): string | null {
  try { return localStorage.getItem(DATA_OWNER_KEY); } catch { return null; }
}

/** Ce que l'ouverture du lien pourrait faire perdre. */
function atRisk(): string | null {
  if (useTimerStore.getState().active) return "Ta session en cours sera terminée (le temps déjà fait est compté).";
  const doneTasks = useSessionStore.getState().todos.some((t) => t.status === "done");
  const notes = useNotesStore.getState().notes.length > 0;
  if (doneTasks || notes) return "Tes tâches faites et tes post-its restent en place.";
  return null;
}

export default function GoLauncher() {
  const router = useRouter();
  const [problem, setProblem] = useState<Problem | null>(null);
  const [pending, setPending] = useState<Pending | null>(null);
  const started = useRef(false);

  useEffect(() => {
    if (started.current) return;
    started.current = true;
    const params = new URLSearchParams(window.location.search);
    const routineId = params.get("routine");
    const last = params.get("last") === "1";
    const go = { push: (href: string) => router.replace(href) };

    void (async () => {
      if (!routineId && !last) {
        setProblem({ title: "Ce lien ne lance rien.", detail: "Il lui manque une routine." });
        return;
      }
      // Avec Supabase, il faut être connecté (sans Supabase, l'app est locale).
      if (supabase) {
        const uid = await getSignedInUserId();
        if (!uid) {
          setProblem({ title: "Connecte-toi d'abord.", detail: "Puis rouvre ce lien." });
          return;
        }
        await waitFor(() => getSyncedUserId() === uid, SYNC_WAIT_MS);
        // Les données de ce navigateur doivent être celles de ce compte.
        if (localOwner() !== uid) {
          setProblem({ title: "Ouvre FocusFlow une fois sur cet appareil.", detail: "Puis rouvre ce lien." });
          return;
        }
      }
      await waitFor(() => useTimerStore.getState().hydrated, SYNC_WAIT_MS);

      let name: string;
      let run: () => void;
      if (routineId) {
        const routine: Routine | undefined = useRoutineStore.getState().routines.find((r) => r.id === routineId);
        if (!routine) {
          setProblem({ title: "Routine introuvable.", detail: "Elle a peut-être été supprimée." });
          return;
        }
        name = routine.name;
        run = () => {
          closeActiveSession();
          applyRoutine(routine);
          useTimerStore.getState().resetAll();
          go.push("/session");
        };
      } else {
        const plan = resolveLaunch(RELAUNCH_LAST, buildQuickContext());
        if (!plan.launchable || !plan.media) {
          setProblem({ title: "Rien à relancer pour l'instant.", detail: plan.error });
          return;
        }
        name = plan.media.title ?? "comme la dernière fois";
        run = () => {
          void launchFromQuick(RELAUNCH_LAST, go, undefined, undefined, { keepBoard: true }).then((out) => {
            if (!out.ok) { setPending(null); setProblem({ title: "Rien à relancer pour l'instant.", detail: out.message }); }
          });
        };
      }

      const risk = atRisk();
      if (risk) setPending({ name, detail: risk, run });
      else run();
    })();
  }, [router]);

  const home = (
    <Link
      href="/"
      className="inline-block rounded-lg border border-foreground/15 px-4 py-2 text-sm text-foreground/75 hover:text-foreground hover:border-foreground/30 transition-colors"
    >
      Retour à l&apos;accueil
    </Link>
  );

  return (
    <main className="min-h-screen bg-background text-foreground flex items-center justify-center px-6">
      {problem ? (
        <div className="max-w-sm text-center space-y-3" role="alert" data-testid="go-problem">
          <p className="text-lg font-medium">{problem.title}</p>
          {problem.detail && <p className="text-sm text-foreground/55">{problem.detail}</p>}
          <div className="pt-2">{home}</div>
        </div>
      ) : pending ? (
        <div className="max-w-sm text-center space-y-3" data-testid="go-confirm">
          <p className="text-lg font-medium">Lancer {pending.name} ?</p>
          <p className="text-sm text-foreground/55">{pending.detail}</p>
          <div className="flex flex-wrap justify-center gap-2 pt-2">
            <button
              onClick={() => pending.run()}
              className="rounded-lg bg-focus px-4 py-2 text-sm font-medium text-background hover:opacity-90 transition-opacity"
            >
              Lancer
            </button>
            {home}
          </div>
        </div>
      ) : (
        <div className="flex flex-col items-center gap-3" role="status" aria-live="polite">
          <div className="w-5 h-5 rounded-full border-2 border-foreground/20 border-t-foreground/60 animate-spin" />
          <p className="font-mono text-[10px] uppercase tracking-[0.14em] text-foreground/35">Lancement</p>
        </div>
      )}
    </main>
  );
}
