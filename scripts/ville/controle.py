# Controle des images finales : montee de la lumiere et eclairs (WCAG 2.3.1).  python controle.py <images> [images par seconde]
import sys, glob, numpy as np, cv2
d, ips = sys.argv[1], float((sys.argv[2:] or ["30"])[0]); F = sorted(glob.glob(d + "/[0-9]*.jpg")); F = [f for f in F if not f.endswith(".tmp.jpg")]; n = len(F); G = np.stack([cv2.resize(cv2.imread(f, 0), (96, 54), interpolation=cv2.INTER_AREA) for f in F]).astype(np.float32) / 255
lin = np.where(G <= .04045, G / 12.92, ((G + .055) / 1.055) ** 2.4); m = lin.mean((1, 2)); print(n, "images ; luminance moyenne (sRVB)", [round(float(v), 2) for v in G.mean((1, 2))[:: max(n // 14, 1)]]); print("recul de lumiere le plus fort entre deux images", round(float(np.diff(m).min()), 4), "montee la plus forte", round(float(np.diff(m).max()), 4))
# eclair (WCAG 2.3.1) : aller-retour d'au moins 10 % de luminance ; on compte, par bloc, les changements de sens sur une seconde glissante
def eclairs(x):
    s, ref, t = 0, x[0], []
    for i, v in enumerate(x):
        if s >= 0 and v < ref - .1: t.append(i); s, ref = -1, v
        elif s <= 0 and v > ref + .1: t.append(i); s, ref = 1, v
        elif (s >= 0 and v > ref) or (s <= 0 and v < ref): ref = v
    return t
T = [[eclairs(lin[:, y, x]) for x in range(96)] for y in range(54)]; pire = 0
for i in range(n): A = np.array([[sum(i <= k < i + ips for k in T[y][x]) // 2 for x in range(96)] for y in range(54)]) if i % int(ips / 2) == 0 else None; pire = max(pire, float((A > 3).mean())) if A is not None else pire
print("part de l'image a plus de 3 eclairs par seconde, au pire moment :", round(pire * 100, 2), "% (seuil : 25 % d'un champ de 10 degres)")
