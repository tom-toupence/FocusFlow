import type { Metadata } from "next";
import GoLauncher from "@/components/GoLauncher";

// Lien de lancement (widgets iPhone, raccourcis) : /go?routine=<id> applique une
// routine, /go?last=1 relance comme la dernière fois, puis ouvre /session.
// Hors AuthGate : la page vérifie la connexion et répond par un message court.
export const metadata: Metadata = { title: "Lancement · FocusFlow", robots: { index: false }, referrer: "no-referrer" };

export default function Page() {
  return <GoLauncher />;
}
