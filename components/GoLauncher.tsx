"use client";

import { useEffect, useRef, useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { supabase, getSignedInUserId } from "@/lib/supabase";
import { applyRoutine } from "@/lib/routines";
import { closeActiveSession } from "@/lib/sessionEnd";
import { launchFromQuick, RELAUNCH_LAST } from "@/lib/launch";
import { useTimerStore } from "@/store/timerStore";
import { useRoutineStore, type Routine } from "@/store/routineStore";
import { useSessionStore } from "@/store/sessionStore";
import { useNotesStore } from "@/store/notesStore";

// Une routine absente d'ici peut encore arriver de la synchro (user_state) juste
// après la connexion : on l'attend un peu avant de dire qu'elle n'existe pas.
const ROUTINE_WAIT_MS = 6000;

type Problem = { title: string; detail?: string };

function waitForRoutine(id: string, ms: number): Promise<Routine | null> {
  const find = () => useRoutineStore.getState().routines.find((r) => r.id === id) ?? null;
  const now = find();
  if (now) return Promise.resolve(now);
  return new Promise((resolve) => {
    const stop = useRoutineStore.subscribe(() => {
      const r = find();
      if (r) { stop(); clearTimeout(timer); resolve(r); }
    });
    const timer = setTimeout(() => { stop(); resolve(find()); }, ms);
  });
}

function waitForTimer(): Promise<void> {
  if (useTimerStore.getState().hydrated) return Promise.resolve();
  return new Promise((resolve) => {
    const stop = useTimerStore.subscribe((s) => { if (s.hydrated) { stop(); resolve(); } });
  });
}

export default function GoLauncher() {
  const router = useRouter();
  const [problem, setProblem] = useState<Problem | null>(null);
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
      if (supabase && !(await getSignedInUserId())) {
        setProblem({ title: "Connecte-toi d'abord.", detail: "Puis rouvre ce lien." });
        return;
      }
      await waitForTimer();

      if (routineId) {
        const routine = await waitForRoutine(routineId, ROUTINE_WAIT_MS);
        if (!routine) {
          setProblem({ title: "Routine introuvable.", detail: "Elle a peut-être été supprimée." });
          return;
        }
        // Comme les autres départs directs : session précédente close, minuteur
        // neuf, tâches faites et post-its retirés.
        closeActiveSession();
        applyRoutine(routine);
        useTimerStore.getState().resetAll();
        useSessionStore.getState().clearDone();
        useNotesStore.getState().clearAll();
        go.push("/session");
        return;
      }

      const out = await launchFromQuick(RELAUNCH_LAST, go);
      if (!out.ok) setProblem({ title: "Rien à relancer pour l'instant.", detail: out.message });
    })();
  }, [router]);

  return (
    <main className="min-h-screen bg-background text-foreground flex items-center justify-center px-6">
      {problem ? (
        <div className="max-w-sm text-center space-y-3" role="alert" data-testid="go-problem">
          <p className="text-lg font-medium">{problem.title}</p>
          {problem.detail && <p className="text-sm text-foreground/55">{problem.detail}</p>}
          <Link
            href="/"
            className="inline-block mt-2 rounded-lg border border-foreground/15 px-4 py-2 text-sm text-foreground/75 hover:text-foreground hover:border-foreground/30 transition-colors"
          >
            Retour à l&apos;accueil
          </Link>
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
