import { test, expect, prepare, open } from "./fixtures";
import type { Page } from "@playwright/test";

// Lien de lancement (/go, widgets iPhone) et sections du profil sans Supabase.

async function seedRoutine(page: Page) {
  await page.addInitScript(() => {
    localStorage.setItem("focusflow-routines", JSON.stringify({
      state: {
        routines: [{
          id: "r-deep", name: "Deep Tokyo", color: "#22d3ee", preset: "custom",
          workDuration: 40, shortBreakDuration: 8, longBreakDuration: 20, sessionsBeforeLongBreak: 3,
          tasks: ["Relire le chapitre 2"], media: { kind: "video", ref: "abao-03" },
        }],
      },
      version: 0,
    }));
  });
}

test("/go?routine=<id> applique la routine et ouvre /session avec son média", async ({ page }) => {
  await prepare(page);
  await seedRoutine(page);
  await page.goto("/go?routine=r-deep");
  await page.waitForURL("**/session");
  await page.waitForFunction(() => (window as unknown as { __yt?: { loaded: string[] } }).__yt?.loaded.length === 1);
  const loaded = await page.evaluate(() => (window as unknown as { __yt: { loaded: string[] } }).__yt.loaded);
  expect(loaded).toEqual(["reyJo2i3kik"]);
  await expect(page.getByRole("timer").first()).toHaveText(/^(40:00|39:5\d)$/);
});

test("/go avec une tâche faite et un post-it : rien n'est touché avant « Lancer »", async ({ page }) => {
  await prepare(page);
  await seedRoutine(page);
  await page.addInitScript(() => {
    if (sessionStorage.getItem("seeded")) return;
    sessionStorage.setItem("seeded", "1");
    localStorage.setItem("focusflow-session", JSON.stringify({
      state: { selectedVideoId: null, selectedPlaylistId: null, playQueue: false, customVideos: [],
        todos: [{ id: "t-done", text: "Déjà fait", status: "done", priority: "normal", pomodoroEstimate: 1, pomodorosUsed: 1 }] },
      version: 0,
    }));
    localStorage.setItem("focusflow-notes", JSON.stringify({ state: { notes: [{ id: "n1", text: "Idée", x: 40, y: 40, color: "yellow" }] }, version: 0 }));
  });
  await page.goto("/go?routine=r-deep");
  const confirm = page.getByTestId("go-confirm");
  await expect(confirm).toContainText("Lancer Deep Tokyo ?");
  // Toujours sur /go, rien de lancé ni de retiré.
  expect(new URL(page.url()).pathname).toBe("/go");
  const before = await page.evaluate(() => localStorage.getItem("focusflow-session") ?? "");
  expect(before).toContain("t-done");

  await confirm.getByRole("button", { name: "Lancer" }).click();
  await page.waitForURL("**/session");
  await page.waitForFunction(() => (window as unknown as { __yt?: { loaded: string[] } }).__yt?.loaded.length === 1);
  const after = await page.evaluate(() => ({
    session: localStorage.getItem("focusflow-session") ?? "",
    notes: localStorage.getItem("focusflow-notes") ?? "",
  }));
  expect(after.session).toContain("t-done");
  expect(after.notes).toContain("Idée");
});

test("/go avec une routine inconnue : message court et lien vers l'accueil", async ({ page }) => {
  await prepare(page);
  await page.goto("/go?routine=inconnue");
  const box = page.getByTestId("go-problem");
  await expect(box).toContainText("Routine introuvable.");
  await box.getByRole("link", { name: "Retour à l'accueil" }).click();
  await page.waitForURL((u) => u.pathname === "/");
});

test("profil sans compte : appareils et widget expliqués, sans bouton", async ({ page }) => {
  await prepare(page);
  await open(page, "/");
  await page.getByTitle("Mon profil").click();
  const devices = page.getByTestId("devices-settings");
  await expect(devices).toContainText("Appareils connectés");
  await expect(devices).toContainText("Avec un compte, tu verras ici les appareils où FocusFlow est ouvert.");
  await expect(devices.getByRole("button")).toHaveCount(0);
  await expect(page.getByTestId("status-link-settings")).toContainText("Avec un compte");
});
