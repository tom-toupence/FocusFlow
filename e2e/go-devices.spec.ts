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

test("/go avec une routine inconnue : message court et lien vers l'accueil", async ({ page }) => {
  await prepare(page);
  await page.goto("/go?routine=inconnue");
  const box = page.getByTestId("go-problem");
  await expect(box).toContainText("Routine introuvable.", { timeout: 15_000 });
  await box.getByRole("link", { name: "Retour à l'accueil" }).click();
  await page.waitForURL((u) => u.pathname === "/");
});

test("profil sans compte : appareils et widget expliqués, sans bouton", async ({ page }) => {
  await prepare(page);
  await open(page, "/");
  await page.getByTitle("Mon profil").click();
  const devices = page.getByTestId("devices-settings");
  await expect(devices).toContainText("Appareils connectés");
  await expect(devices).toContainText("Avec un compte, tu verras ici les appareils où tu es connecté.");
  await expect(devices.getByRole("button")).toHaveCount(0);
  await expect(page.getByTestId("status-link-settings")).toContainText("Avec un compte");
});
