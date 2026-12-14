import { describe, expect, it } from "vitest";
import { agoLabel, describeDevice, deviceAlert, getDeviceId, isDeviceId, DEVICE_ID_KEY } from "./device";

const UA = {
  firefoxWin: "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:133.0) Gecko/20100101 Firefox/133.0",
  chromeWin: "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
  edgeWin: "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36 Edg/131.0.0.0",
  safariMac: "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.1 Safari/605.1.15",
  safariIphone: "Mozilla/5.0 (iPhone; CPU iPhone OS 18_1 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.1 Mobile/15E148 Safari/604.1",
  chromeIphone: "Mozilla/5.0 (iPhone; CPU iPhone OS 18_1 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) CriOS/131.0.6778.73 Mobile/15E148 Safari/604.1",
  chromeAndroid: "Mozilla/5.0 (Linux; Android 14; Pixel 8) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Mobile Safari/537.36",
  chromeAndroidTab: "Mozilla/5.0 (Linux; Android 14; SM-X710) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
  samsung: "Mozilla/5.0 (Linux; Android 14; SM-S921B) AppleWebKit/537.36 (KHTML, like Gecko) SamsungBrowser/26.0 Chrome/122.0.0.0 Mobile Safari/537.36",
  firefoxLinux: "Mozilla/5.0 (X11; Linux x86_64; rv:133.0) Gecko/20100101 Firefox/133.0",
  ipadOld: "Mozilla/5.0 (iPad; CPU OS 12_2 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/12.1 Mobile/15E148 Safari/604.1",
};

describe("describeDevice", () => {
  it.each([
    [UA.firefoxWin, 0, "Firefox sur Windows", "desktop"],
    [UA.chromeWin, 0, "Chrome sur Windows", "desktop"],
    [UA.edgeWin, 0, "Edge sur Windows", "desktop"],
    [UA.safariMac, 0, "Safari sur Mac", "desktop"],
    [UA.safariMac, 5, "Safari sur iPad", "tablet"],
    [UA.safariIphone, 5, "Safari sur iPhone", "phone"],
    [UA.chromeIphone, 5, "Chrome sur iPhone", "phone"],
    [UA.chromeAndroid, 5, "Chrome sur Android", "phone"],
    [UA.chromeAndroidTab, 5, "Chrome sur tablette Android", "tablet"],
    [UA.samsung, 5, "Samsung Internet sur Android", "phone"],
    [UA.firefoxLinux, 0, "Firefox sur Linux", "desktop"],
    [UA.ipadOld, 5, "Safari sur iPad", "tablet"],
  ])("%s", (ua, touch, label, kind) => {
    expect(describeDevice(ua, touch)).toEqual({ label, kind });
  });

  it("user agent vide : libellé générique", () => {
    expect(describeDevice("")).toEqual({ label: "Navigateur", kind: "desktop" });
  });
});

describe("getDeviceId", () => {
  it("tire un UUID une fois puis le relit", () => {
    const map = new Map<string, string>();
    const storage = { getItem: (k: string) => map.get(k) ?? null, setItem: (k: string, v: string) => void map.set(k, v) };
    const a = getDeviceId(storage);
    expect(isDeviceId(a)).toBe(true);
    expect(map.get(DEVICE_ID_KEY)).toBe(a);
    expect(getDeviceId(storage)).toBe(a);
  });

  it("valeur stockée invalide : remplacée", () => {
    const map = new Map<string, string>([[DEVICE_ID_KEY, "pas-un-uuid"]]);
    const storage = { getItem: (k: string) => map.get(k) ?? null, setItem: (k: string, v: string) => void map.set(k, v) };
    expect(isDeviceId(getDeviceId(storage))).toBe(true);
  });

  it("stockage bloqué : un id quand même, stable pendant le chargement", () => {
    const storage = { getItem: () => { throw new Error("blocked"); }, setItem: () => { throw new Error("blocked"); } };
    const a = getDeviceId(storage);
    expect(isDeviceId(a)).toBe(true);
    expect(getDeviceId(storage)).toBe(a);
  });
});

describe("agoLabel", () => {
  const now = 1_000_000_000_000;
  it("formats", () => {
    expect(agoLabel(now - 10_000, now)).toBe("à l'instant");
    expect(agoLabel(now - 5 * 60_000, now)).toBe("il y a 5 min");
    expect(agoLabel(now - 3 * 3600_000, now)).toBe("il y a 3 h");
    expect(agoLabel(now - 2 * 86400_000, now)).toBe("il y a 2 j");
  });
});


describe("deviceAlert", () => {
  const ev = (p: Partial<{ id: number; deviceId: string; kind: "new" | "session"; label: string; sessionStartedAt: number | null }> = {}) =>
    ({ id: 1, deviceId: "b", kind: "session" as const, label: "Safari sur iPhone", sessionStartedAt: 1000, ...p });

  it("rien pour cet appareil", () => {
    expect(deviceAlert({ event: ev({ deviceId: "a" }), selfId: "a", seen: new Set() })).toBeNull();
  });
  it("nouvel appareil", () => {
    expect(deviceAlert({ event: ev({ id: 7, kind: "new", label: "Firefox sur Windows", sessionStartedAt: null }), selfId: "a", seen: new Set() }))
      .toEqual({ key: "n:7", kind: "new", title: "Nouvel appareil connecté : Firefox sur Windows" });
  });
  it("session : une seule alerte par (appareil, début de session)", () => {
    const first = deviceAlert({ event: ev(), selfId: "a", seen: new Set() });
    expect(first).toEqual({ key: "s:b:1000", kind: "session", title: "Une session a démarré sur Safari sur iPhone" });
    expect(deviceAlert({ event: ev({ id: 2 }), selfId: "a", seen: new Set([first!.key]) })).toBeNull();
    expect(deviceAlert({ event: ev({ id: 3, sessionStartedAt: 5000 }), selfId: "a", seen: new Set([first!.key]) })).not.toBeNull();
  });
});
