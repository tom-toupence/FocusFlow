import { describe, expect, it } from "vitest";
import {
  buildStatusFeed, dateInZone, isSessionLive, isStatusToken, shiftDate, validTimeZone,
  SESSION_STALE_MS, type DeviceRow, type StatusInput,
} from "./statusFeed";

// 14 décembre 2026, 23:30 UTC = 15 décembre 00:30 à Paris.
const NOW = Date.UTC(2026, 11, 14, 23, 30, 0);
const MIN = 60_000;

const device = (p: Partial<DeviceRow>): DeviceRow => ({
  device_id: "d", label: "Firefox sur Windows", kind: "desktop",
  first_seen: NOW - 30 * 86400_000, last_seen: NOW - MIN,
  in_session: false, session_running: false, session_started_at: null, session_ends_at: null,
  session_mode: null, activity: null, ...p,
});

const base = (p: Partial<StatusInput> = {}): StatusInput => ({
  now: NOW, timeZone: "Europe/Paris", origin: "https://focusflow.test",
  devices: [], work: [], goal: null, routines: null, ...p,
});

describe("jeton", () => {
  it("forme produite par create_status_feed (32 octets en base64url)", () => {
    const t = Buffer.from(new Uint8Array(32).map((_, i) => (i * 37 + 251) % 256)).toString("base64url");
    expect(t).toHaveLength(43);
    expect(isStatusToken(t)).toBe(true);
  });
  it.each(["", "abc", "a".repeat(42), "a".repeat(44), "a".repeat(42) + "=", "a".repeat(42) + "/", "../" + "a".repeat(40), 42])(
    "refuse %s", (v) => expect(isStatusToken(v)).toBe(false));
});

describe("fuseau", () => {
  it("valide ou défaut", () => {
    expect(validTimeZone("America/New_York")).toBe("America/New_York");
    expect(validTimeZone("UTC")).toBe("UTC");
    expect(validTimeZone(null)).toBe("Europe/Paris");
    expect(validTimeZone("Mars/Olympus")).toBe("Europe/Paris");
    expect(validTimeZone("Europe/Paris; drop")).toBe("Europe/Paris");
    expect(validTimeZone("x".repeat(80))).toBe("Europe/Paris");
  });
  it("date locale", () => {
    expect(dateInZone(NOW, "Europe/Paris")).toBe("2026-12-15");
    expect(dateInZone(NOW, "America/New_York")).toBe("2026-12-14");
    expect(shiftDate("2026-03-01", -1)).toBe("2026-02-28");
    expect(shiftDate("2026-12-31", 1)).toBe("2027-01-01");
  });
});

describe("buildStatusFeed", () => {
  it("session en cours sur un autre appareil", () => {
    const feed = buildStatusFeed(base({
      devices: [
        device({ device_id: "a", label: "Firefox sur Windows", last_seen: NOW - 10 * MIN }),
        device({
          device_id: "b", label: "Safari sur iPhone", kind: "phone", last_seen: NOW - 20_000, session_heartbeat: NOW - 20_000,
          in_session: true, session_running: true, session_mode: "work",
          session_started_at: NOW - 5 * MIN, session_ends_at: NOW + 20 * MIN, activity: "En focus · Lofi Kyoto",
        }),
      ],
    }));
    expect(feed.v).toBe(1);
    expect(feed.now).toBe("2026-12-14T23:30:00.000Z");
    expect(feed.session).toEqual({
      active: true, device: "Safari sur iPhone", kind: "phone", mode: "work",
      startedAt: new Date(NOW - 5 * MIN).toISOString(), endsAt: new Date(NOW + 20 * MIN).toISOString(),
      activity: "En focus · Lofi Kyoto",
    });
    expect(feed.devices.map((d) => [d.label, d.inSession])).toEqual([["Safari sur iPhone", true], ["Firefox sur Windows", false]]);
  });

  it("session en pause : active false, pas de fin", () => {
    const feed = buildStatusFeed(base({
      devices: [device({ in_session: true, session_running: false, session_mode: "short-break", session_started_at: NOW - MIN, session_heartbeat: NOW - MIN })],
    }));
    expect(feed.session?.active).toBe(false);
    expect(feed.session?.mode).toBe("short-break");
    expect(feed.session?.endsAt).toBeNull();
  });

  it("aucune session, ou session d'un appareil muet", () => {
    expect(buildStatusFeed(base()).session).toBeNull();
    const stale = buildStatusFeed(base({
      devices: [device({ in_session: true, session_running: true, last_seen: NOW - 10_000, session_heartbeat: NOW - SESSION_STALE_MS - 1 })],
    }));
    expect(stale.session).toBeNull();
    expect(stale.devices[0].inSession).toBe(false);
  });

  it("téléphone verrouillé : fin connue crue 15 min au plus après le dernier battement", () => {
    const row = { in_session: true, session_running: true, session_started_at: NOW - 15 * MIN };
    const at = (hb: number, ends: number | null, mode = "work") =>
      buildStatusFeed(base({ devices: [device({ ...row, session_heartbeat: NOW - hb, session_ends_at: ends, session_mode: mode })] })).session;
    expect(at(10 * MIN, NOW + 10 * MIN)?.active).toBe(true);
    expect(at(10 * MIN, NOW - 10 * MIN)).toBeNull();
    expect(at(16 * MIN, NOW + 10 * MIN)).toBeNull();
    // Flowtime (pas de fin) : la même borne de 15 min.
    expect(at(10 * MIN, null, "flow")?.mode).toBe("flow");
    expect(at(16 * MIN, null, "flow")).toBeNull();
    // Minuteur en pause : seul le battement compte.
    expect(isSessionLive({ inSession: true, running: false, heartbeat: NOW - 4 * MIN, endsAt: null, mode: "work" }, NOW)).toBe(false);
    // last_seen frais ne suffit pas : c'est le battement de /session qui compte.
    expect(isSessionLive({ inSession: true, running: true, heartbeat: 0, endsAt: null, mode: "work" }, NOW)).toBe(false);
  });

  it("appareil neuf (moins de 48 h)", () => {
    const feed = buildStatusFeed(base({
      devices: [
        device({ device_id: "n", first_seen: NOW - 2 * 3600_000 }),
        device({ device_id: "o", first_seen: NOW - 49 * 3600_000, last_seen: NOW - 2 * MIN }),
      ],
    }));
    expect(feed.devices.map((d) => d.isNew)).toEqual([true, false]);
    expect(feed.devices[0]).not.toHaveProperty("device_id");
  });

  it("aujourd'hui, série et semaine dans le fuseau demandé", () => {
    const work = [
      { date: "2026-12-15", sessions: 2, minutes_worked: 50 },
      { date: "2026-12-14", sessions: 3, minutes_worked: 75 },
      { date: "2026-12-13", sessions: 1, minutes_worked: 25 },
      { date: "2026-12-11", sessions: 4, minutes_worked: 100 },
    ];
    const paris = buildStatusFeed(base({ work, goal: { unit: "minutes", target: 120 } }));
    expect(paris.today).toEqual({ date: "2026-12-15", minutes: 50, sessions: 2, goal: { unit: "minutes", target: 120 }, streak: 3 });
    expect(paris.week).toEqual([
      { date: "2026-12-09", minutes: 0 }, { date: "2026-12-10", minutes: 0 }, { date: "2026-12-11", minutes: 100 },
      { date: "2026-12-12", minutes: 0 }, { date: "2026-12-13", minutes: 25 }, { date: "2026-12-14", minutes: 75 },
      { date: "2026-12-15", minutes: 50 },
    ]);
    // À New York il est encore le 14 : la série compte le 14 et le 13.
    const ny = buildStatusFeed(base({ work, timeZone: "America/New_York" }));
    expect(ny.today.date).toBe("2026-12-14");
    expect(ny.today.streak).toBe(2);
    expect(ny.today.goal).toBeNull();
  });

  it("série : aujourd'hui vide ne casse pas la série d'hier", () => {
    const feed = buildStatusFeed(base({ work: [{ date: "2026-12-14", sessions: 1, minutes_worked: 25 }, { date: "2026-12-13", sessions: 1, minutes_worked: 25 }] }));
    expect(feed.today.streak).toBe(2);
    expect(feed.today.minutes).toBe(0);
  });

  it("routines : liens de lancement absolus, champs filtrés", () => {
    const feed = buildStatusFeed(base({
      routines: { routines: [
        { id: "r 1", name: "Deep work", color: "#22d3ee", tasks: ["secret"], workDuration: 50 },
        { id: "r2", name: "Lecture", color: "javascript:alert(1)" },
        { id: "", name: "Sans id" },
        "n'importe quoi",
      ] },
    }));
    expect(feed.routines).toEqual([
      { id: "r 1", name: "Deep work", color: "#22d3ee", launchUrl: "https://focusflow.test/go?routine=r%201" },
      { id: "r2", name: "Lecture", color: null, launchUrl: "https://focusflow.test/go?routine=r2" },
    ]);
    expect(JSON.stringify(feed)).not.toContain("secret");
  });

  it("objectif invalide : null", () => {
    expect(buildStatusFeed(base({ goal: { unit: "heures", target: 3 } })).today.goal).toBeNull();
    expect(buildStatusFeed(base({ goal: { unit: "pomodoros", target: 0 } })).today.goal).toBeNull();
  });
});
