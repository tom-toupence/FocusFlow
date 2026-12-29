# Masques de vitres des immeubles a texture unique, et marques reelles effacees. Rectangles en % de l'image (x0, y0, x1, y1, regle)
import os, sys, glob; import numpy as np
from PIL import Image, ImageFilter
R = os.path.expanduser(os.environ.get("VILLE_TRAVAIL", "~/ville-travail")) + "/"; OUT = R + "tokyo/tex/"; os.makedirs(OUT, exist_ok=True)
def rep(r, dy, n): return [(r[0], r[1] + dy * k, r[2], r[3] + dy * k, *r[4:]) for k in range(n)]
# prefixe : (fenetres, vitrines deja eclairees, zones a effacer, facade pour mesurer l'etage (x0, y0, x1, y1), periode %, haut d'une fenetre %)
D = {
 "1f341f82": (rep((0, 34, 42.5, 39.9, "tout"), 9.4, 7) + [(71.5, 13.5, 99.5, 19, "tout")], [], [(16, 13.5, 23, 15.5)], (0, 31, 42, 100), 9.4, 34),
 "dcf171dc": ([r for x in ((5.5, 15), (21, 30), (36.3, 45), (51.7, 61)) for y in ((75.5, 78.4), (81.7, 84.7), (87.7, 95.5)) for r in [(x[0], y[0], x[1], y[1], "tout")]] + [(6, 61.7, 30, 65.4, "tout"), (37.3, 61.7, 61, 65.4, "tout"), (6, 68.2, 29.4, 72, "tout"), (37.5, 68.2, 61, 72, "tout"), (0, 11, 23, 27, "tout")], [], [], (0, 74, 65, 97), 6.2, 75.5),
 "4d2c3f34": ([(3.5, 15.5, 12, 97, "pasbrun"), (13, 15.5, 21, 97, "pasbrun"), (24.5, 15.5, 42, 97, "pasbrun")], [(46, 25.7, 100, 32.5), (55.5, 43.8, 77, 52.3), (78, 43.8, 100, 52.3), (55.5, 56, 77, 64.7), (78, 56, 100, 64.7)], [(55, 52.4, 100, 54.5), (55, 64.8, 100, 67)], (0, 15, 45, 97), 5.83, 15.5),
 "2dd3bdd5": ([(0, 50, 49.6, 100, "traits"), (1, 11, 43, 22, "tout")], [], [], (0, 50, 49, 100), 8.33, 50.2),
 "be7583ca": (rep((7, 62.2, 17, 69.2, "tout"), 9.45, 4) + rep((21, 62.2, 31, 69.2, "tout"), 9.45, 4) + [(7, 43.5, 31, 59.5, "tout"), (53, 77, 99.5, 99.5, "tout"), (46, 43, 60, 54.5, "tout"), (0, 0, 100, 12.8, "tout")], [], [(54, 77, 99, 87.4)], (0, 61, 34, 99), 9.45, 62.2),
 "38dbab09": ([(0, 40, 78.5, 95, "sombre"), (0, 11, 44.5, 23.5, "sombre"), (79, 73, 96.5, 99, "tout")], [], [], (0, 39, 78, 95), 11.0, 40),
 "3461ee8c": ([(71, 0, 100, 55, "sombre"), (18.5, 61, 58, 92.5, "bleu"), (48.5, 31, 70.5, 53, "tout"), (78, 61, 99.5, 85, "tout")], [], [], (71, 0, 100, 55), 9.1, 5),
 "9e891744": ([r for x, y0, y1, g in ((6.7, 20, 31.3, "pasbrun"), (24.2, 26, 31.6, "tout"), (33.2, 26.2, 36.3, "tout"), (38.7, 25.3, 31.6, "tout")) for r in rep((x, y0, {6.7: 20.5, 24.2: 27.4, 33.2: 36.4, 38.7: 52.6}[x], min(y1, 31.6), g), 13.0, 6)], [(53.3, 32, 97.5, 44.5)], [], (0, 20, 53, 97), 13.0, 25.3),
 "2aaa4c5f": ([(0, 18, 14.8, 38.6, "tout"), (27, 18, 41, 38.6, "tout"), (49.6, 18, 64, 38.6, "tout"), (10.6, 85.5, 39, 96.8, "tout")], [], [], (0, 16, 93, 41), 25.0, 18),
 "168f378f": ([(0, 76, 64, 100, "traits"), (7, 34, 28, 44.5, "tout"), (12, 52, 33, 69, "tout")], [], [(23, 31, 28, 33), (40, 26, 47, 28.5)], (0, 76, 64, 100), 12, 76),
 "28941f01": ([r for x0, x1, y0, y1 in ((12.2, 19, 23.7, 31), (22.6, 39.5, 20.3, 31.3), (41.7, 46.7, 23.6, 30.4), (49.5, 54.2, 23.6, 30.4)) for r in rep((x0, y0, x1, y1, "tout"), 11.3, 7)], [], [], (0, 20, 56, 99), 11.3, 20.3),
 "99f42491": ([(0, 45, 50, 100, "vert"), (51.3, 29, 69.6, 100, "traits"), (81, 70, 100, 100, "traits"), (13.5, 0, 42.6, 9.5, "vert")], [], [], (0, 45, 50, 100), 5.35, 47),
 "f2779648": ([(0, 17.5, 61, 100, "traits")], [], [], (0, 18, 60, 100), 5.0, 17.5),
 "14e3d574": ([r for x0, x1, y0, y1 in ((2, 8, 34.6, 39.2), (10.5, 16.5, 34.6, 39.2), (32.7, 36, 36, 39.4), (37.7, 41, 36, 39.4)) for r in rep((x0, y0, x1, y1, "tout"), 5.75, 11)], [(53.6, 11, 63, 21.5), (75.5, 11, 93.3, 22)], [(37, 5, 100, 10.5), (55, 0, 100, 10.5), (37.5, 21, 53, 25), (53, 21, 75, 24.5), (75.5, 21.5, 100, 26), (93.4, 18, 100, 23)], (0, 34, 47, 97), 5.75, 34.6),
 "f8c0a550": ([(6.6, 0, 24.3, 64, "pasbrun"), (25.8, 0, 34.2, 64, "pasbrun"), (0, 0, 4.9, 73, "traits"), (35.7, 0, 58.3, 11.3, "traits"), (45.6, 80.7, 75.5, 94, "tout")], [], [(52, 78.5, 64, 80.2)], (5, 0, 35, 64), 6.28, 2),
 "b3e16399": ([(4.5, 35, 52.5, 99, "vert"), (71, 57, 100, 81, "vert")], [], [], (0, 35, 54, 99), 5.35, 36),
 "9359c415": ([(2.4, 26, 14.3, 99, "clair"), (18.8, 26, 26.8, 99, "clair"), (30.3, 26, 38.2, 99, "clair"), (45.6, 25, 54.6, 100, "clair"), (4.8, 0, 34, 9.5, "sombre"), (4.8, 15.5, 34, 21.5, "sombre")], [], [], (0, 26, 55, 99), 8.35, 27),
}
def lisse(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
if __name__ == "__main__":
    for k, (fen, vit, eff, *_r) in D.items():
        p = sorted(glob.glob(f"{R}assets/sk/{k}_gltf/textures/*baseColor*"))[0]; im = Image.open(p).convert("RGB"); a = np.asarray(im).astype(np.float32) / 255; h, w, _ = a.shape; m = np.zeros((h, w), np.float32); e = m.copy(); r, g, b = a[..., 0], a[..., 1], a[..., 2]; L = a.mean(2)
        bo = lambda z: (slice(int(round(z[1] / 100 * h)), int(round(z[3] / 100 * h))), slice(int(round(z[0] / 100 * w)), int(round(z[2] / 100 * w))))
        for z in fen:
            s = bo(z); q = z[4]; v = {"tout": np.ones_like(L), "bleu": lisse(b - r, .008, .035), "vert": lisse(g - r, .02, .07), "clair": lisse(L, .38, .5), "sombre": 1 - lisse(L, .36, .46), "pasbrun": 1 - lisse(r - b, .035, .075), "traits": lisse(L, .06, .11)}[q][s]; m[s] = np.maximum(m[s], v)
        for z in vit: e[bo(z)] = 1
        c = a.copy()
        for z in eff: s = bo(z); c[s] = np.median(c[s].reshape(-1, 3), 0) * .5
        for z in fen: s = bo(z); q = m[s][..., None]; c[s] = c[s] * (1 - .55 * q)
        Image.fromarray((np.clip(c, 0, 1) * 255).astype(np.uint8)).save(f"{OUT}{k}_c.png"); Image.fromarray((np.dstack([m, e, e * 0]) * 255).astype(np.uint8)).save(f"{OUT}{k}_m.png"); print(k, (w, h), "vitres", round(float(m.mean()), 3), flush=True)
