# Essai : la ville validee reagit a une boucle lo-fi fabriquee ici (aucun son exterieur)
#   python musique.py son sortie.wav            python musique.py images cle.npy sortie.wav dossier [part=0/4]
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, math, wave
SR, BPM, IPS = 44100, 76, 30; T8 = 60 / BPM / 2; MES = 4; DUR = MES * 4 * 60 / BPM
def son(p):
    n = int(DUR * SR); G = np.zeros((n, 2)); r = np.random.default_rng(3); hz = lambda m: 440 * 2 ** ((m - 69) / 12)
    def met(x, t, g=1., pan=0.):
        i = int(t * SR); x = x[:max(0, n - i)]; G[i:i + len(x), 0] += x * g * (1 - pan * .6); G[i:i + len(x), 1] += x * g * (1 + pan * .6)
    def piano(m, d, v):
        t = np.arange(int(d * SR)) / SR; f = hz(m); e = np.exp(-t * 1.5) * np.minimum(t / .006, 1) * np.minimum((d - t) / .08, 1); return np.sin(2 * np.pi * f * t + (1.4 * v * np.exp(-t * 5) + .25) * np.sin(2 * np.pi * f * t)) * e * (1 + .12 * np.sin(2 * np.pi * 4.6 * t)) * v
    ACC = [(50, (57, 60, 64, 65)), (43, (53, 57, 59, 64)), (48, (55, 59, 62, 64)), (45, (55, 58, 61, 65))]; swing = lambda k: k * T8 + (T8 * .16 if k % 2 else 0)
    for b, (ba, no) in enumerate(ACC):
        t0 = b * 8 * T8
        for k, v in ((0, .9), (3, .55), (5, .4)): [met(piano(m, T8 * (3.2 if k == 0 else 2), v), t0 + swing(k) + .012 * j, .17, (j - 1.5) * .3) for j, m in enumerate(no)]
        for k, m, d in ((0, ba, 2.6), (3, ba, 1.2), (4, ba + 7 - 12, 1.6), (7, ba - 2, .9)): t = np.arange(int(d * T8 * SR)) / SR; met(np.tanh(1.6 * np.sin(2 * np.pi * hz(m - 12 + 12 * (m < 45)) * t)) * np.exp(-t * 1.8) * np.minimum(t / .008, 1) * np.minimum((d * T8 - t) / .03, 1), t0 + swing(k), .115)
        for k in (0, 3, 5) if b % 2 else (0, 5): t = np.arange(int(.32 * SR)) / SR; met(np.sin(2 * np.pi * (48 * t + 7.5 * (1 - np.exp(-t * 34)))) * np.exp(-t * 11), t0 + swing(k), .44)
        for k in (2, 6): t = np.arange(int(.22 * SR)) / SR; met((np.diff(r.normal(size=len(t) + 1)) * .35 * np.exp(-t * 24) + .5 * np.sin(2 * np.pi * 190 * t) * np.exp(-t * 32)), t0 + swing(k) + .008, .62)
        for k in range(8): t = np.arange(int(.07 * SR)) / SR; met(np.diff(np.diff(r.normal(size=len(t) + 2))) * np.exp(-t * 85), t0 + swing(k), .10 if k % 2 else .16, .4)
        for k, m in ((1, no[3] + 12), (2, no[2] + 12), (6, no[1] + 12), (7, no[3] + 10)): met(piano(m, T8 * 2.4, .5), t0 + swing(k), .20, .5)
    pl = r.normal(size=(n, 2)); F = np.fft.rfft(pl, axis=0); f = np.fft.rfftfreq(n, 1 / SR)[:, None]; pl = np.fft.irfft(F / np.sqrt(np.maximum(f, 60)) * (f > 250) * np.exp(-f / 5200), n, axis=0); G += pl / np.abs(pl).max() * .055
    F = np.fft.rfft(G, axis=0); G = np.fft.irfft(F / np.sqrt(1 + (f / 8500) ** 4), n, axis=0); G = np.tanh(G * 1.5); G = G / np.abs(G).max() * .86
    w = wave.open(p, "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((G * 32767).astype("<i2").tobytes()); w.close(); print("son", round(DUR, 2), "s")
def analyse(p):
    """comme l'AnalyserNode du navigateur : FFT de 2048, lissage, 8 bandes de 0 a 1"""
    w = wave.open(p); x = np.frombuffer(w.readframes(w.getnframes()), "<i2").reshape(-1, 2).mean(1) / 32768; N = 2048; fen = np.blackman(N); B = np.geomspace(35, 9000, 9); f = np.fft.rfftfreq(N, 1 / SR); n = int(len(x) / SR * IPS); E = []
    x = np.concatenate([x[-N:], x])
    for i in range(n): a = np.abs(np.fft.rfft(x[int(i / IPS * SR):][:N] * fen)) / N; d = 20 * np.log10(np.array([a[(f >= u) & (f < v)].max(initial=1e-6) for u, v in zip(B, B[1:])]) + 1e-6); E.append(d)
    E = np.array(E); lo, hi = np.percentile(E, 12, 0), np.percentile(E, 97, 0); E = np.clip((E - lo) / (hi - lo), 0, 1); S = np.zeros_like(E); c = E[-1].copy()
    for i in range(2 * n): e = E[i % n]; c = np.where(e > c, c + (e - c) * .62, c + (e - c) * .16); S[i % n] = c          # montee rapide, descente lente
    return S
def images(cle, wav, sortie, part="0/1", seul=None, debut="0"):
    from sequence import CAL, Cam, Prise; from plan import A0, ANG; from post import developpe; from PIL import Image
    K = Prise(cle); H, W = K.Z.shape; T = Cam(1., W, H); P = T.monde(np.minimum(K.Z, 3000)); x, y = P[..., 0] - A0[0], P[..., 1] - A0[1]; c, s = math.cos(ANG), math.sin(ANG); t, q = x * c + y * s, -x * s + y * c; h = P[..., 2]; S = analyse(wav); n = len(S); os.makedirs(sortie, exist_ok=True)
    # chaque immeuble suit une bande de frequences : l'angle prend les basses, ses voisins les mediums, le fond les aigus
    bande = (np.floor(t / 23).astype(int) * 7 + np.floor(q / 15).astype(int) * 5) % 8; angle = (t > 9) & (t < 38) & (q > 55) & (q < 84); bande[angle] = 0; bande[(t >= 38) & (t < 70) & (q > 55) & (q < 84)] = 2; haut = np.where(K.Z > 380, 95., 46.); haut[angle] = 40
    air = np.where(K.Z1 < 70, K.Z1, 70 - 6000 * np.log(np.clip(K.air, .655, 1)))
    ((rf, _), (re, _)), (f, e) = K.rang, K.part; i0, k0 = [int(v) for v in part.split("/")]
    for i in ([int(v) for v in seul.split(",")] if seul else range(i0, n, k0)):
        p = f"{sortie}/{i:04d}.jpg"
        if os.path.exists(p): continue
        B = S[i]; dans = np.clip((B[bande] * haut - h) / 2.2 + .5, 0, 1); C = np.zeros((H, W, 3), np.float32); moy = float(B.mean())
        for j, k in enumerate(CAL):
            if k in ("fenetres", "magasin"): G = (1 - f) * (.35 + .7 * moy) + f * (.05 + np.clip(dans + (rf < .10), 0, 1))
            elif k.startswith("ens"): m = dict(ens_angle=B[0], ens_droite=B[2], ens_avenue=B[4], ens_gauche=B[5], ens_loin=moy)[k]; G = (1 - e) * (.08 + 1.1 * m) + e * (.012 + 1.15 * dans)
            elif k == "ecr_angle": G = .10 + 1.15 * B[0] ** 1.5
            elif k == "ecr_autres": G = .16 + B[3] ** 1.3
            elif k.startswith("rue"): G = .72 + .30 * B[1]
            else: G = 1.
            C += K.L[..., 3 * j:3 * j + 3] * (G[..., None] if np.ndim(G) else np.float32(G))
        Image.fromarray(developpe(C, air, dict(graine=i + 3))).save(p + ".tmp.jpg", quality=95, subsampling=0); os.replace(p + ".tmp.jpg", p)
    print("fini", part, n)
if __name__ == "__main__": a = [v for v in sys.argv[2:] if "=" not in v]; k = dict(v.split("=") for v in sys.argv[2:] if "=" in v); globals()[sys.argv[1]](*a, **k)
