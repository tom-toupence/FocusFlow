# Livrees de bus dessinees ici (compagnie inventee), aux coordonnees UV du modele : couleur, emission
import os, sys, random; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import enseignes as E
from chemins import RACINE
K = 2.56; OUT = RACINE + "tokyo/tex/"; W, H = 4096, 2048
B = lambda x0, y0, x1, y1: (int(x0 * K), int((800 - y1) * K), int(x1 * K), int((800 - y0) * K))      # coordonnees releves a l'envers -> image a l'endroit
def interieur(d, e, z, r, bas=0.0):
    """interieur de bus vu par la vitre : plafond lumineux, barres, sieges, voyageurs"""
    x0, y0, x1, y1 = z; h, w = y1 - y0, x1 - x0
    for i in range(h): v = i / h; c = .46 - .24 * v; e.line((x0, y0 + i, x1, y0 + i), fill=tuple(int(255 * c * q) for q in (1, .95, .82)))
    e.rectangle((x0, y0, x1, y0 + int(h * .13)), fill=(236, 232, 214)); u = K * 1.0
    for x in range(int(x0 - r.uniform(0, 60)), x1, int(58 * u)): e.rectangle((max(x0, x), y0 + int(h * .24), min(x1, x + int(50 * u)), y0 + int(h * .66)), fill=(22, 26, 34)) if x + 50 * u > x0 else None
    for x in range(int(x0 + r.uniform(0, 30)), x1, int(54 * u)): t = int(26 * u); e.rounded_rectangle((x, y1 - int(h * .42), x + t, y1 + 20), int(6 * u), fill=r.choice(((28, 52, 96), (30, 60, 110), (24, 46, 88))))
    for x in range(int(x0 + 10), x1, int(38 * u)):
        if r.random() < .55: k = r.uniform(.8, 1.15) * 11 * u; cx = x + r.uniform(0, 16) * u; cy = y1 - h * r.uniform(.36, .62); c = r.choice(((22, 20, 22), (40, 34, 34), (70, 60, 54), (26, 30, 46), (120, 112, 104))); e.ellipse((cx - k * .55, cy - k * .7, cx + k * .55, cy + k * .7), fill=r.choice(((52, 38, 30), (24, 20, 20), (30, 26, 24)))); e.rounded_rectangle((cx - k, cy + k * .6, cx + k, y1 + 30), int(k * .6), fill=c)
    for x in range(int(x0 + 20 * u), x1, int(62 * u)): e.rectangle((x, y0, x + int(1.6 * u), y1), fill=(236, 170, 40))
def bus(nom, corps, bande, bas, bas2, graine):
    r = random.Random(graine); im = Image.new("RGB", (W, H), corps); d = ImageDraw.Draw(im); em = Image.new("RGB", (W, H), (0, 0, 0)); e = ImageDraw.Draw(em); NO = (16, 16, 18)
    for x0, x1, yb, yt, sens in ((365, 1600, 60, 340, 1), (370, 1600, 478, 772, -1), (0, 300, 70, 330, 0), (0, 300, 500, 780, 0)):
        d.rectangle(B(x0, yb - 60, x1, yt + 40), fill=corps); h = yt - yb; d.rectangle(B(x0, yb - 60, x1, yb + h * .16), fill=bas2); d.rectangle(B(x0, yb + h * .16, x1, yb + h * .30), fill=bas)
        if sens: X0, Y0, X1, Y1 = B(x0, yb + h * .16, x1, yb + h * .62); q = (X0, X1) if sens > 0 else (X1, X0); d.polygon([(q[0] + (q[1] - q[0]) * .05, Y1), (q[0] + (q[1] - q[0]) * .30, Y1), (q[0] + (q[1] - q[0]) * .52, Y0), (q[0] + (q[1] - q[0]) * .40, Y0)], fill=bas)
        d.rectangle(B(x0, yt - h * .10, x1, yt + 40), fill=bande)
    # bandeau vitre noir, vitres eclairees
    d.rectangle(B(430, 152, 1550, 290), fill=NO); d.rectangle(B(545, 590, 1540, 732), fill=NO); d.rectangle(B(418, 480, 538, 727), fill=NO)
    for z in ((437, 192, 503, 278), (530, 190, 577, 270), (610, 192, 795, 278), (810, 162, 945, 278), (960, 162, 1095, 278), (1110, 162, 1243, 278), (1258, 192, 1403, 278), (1436, 172, 1540, 256), (562, 598, 710, 716), (725, 598, 850, 655), (870, 628, 968, 700), (1013, 603, 1112, 695), (1143, 630, 1328, 716), (1343, 630, 1528, 716), (427, 508, 474, 694), (490, 508, 530, 694), (22, 240, 275, 276), (12, 596, 296, 704)): d.rectangle(B(*z), fill=(20, 24, 26)); interieur(d, e, B(*z), r)
    for x0, x1, y0, y1 in ((610, 795, 238, 278), (810, 945, 236, 278), (960, 1095, 236, 278), (1110, 1243, 236, 278), (1258, 1403, 236, 278), (1143, 1328, 672, 716), (1343, 1528, 672, 716)):
        for q in (e, d): q.rectangle(B(x0, y0 - 3, x1, y0), fill=NO if q is d else (0, 0, 0)); q.rectangle(B((x0 + x1) / 2 - 1.5, y0, (x0 + x1) / 2 + 1.5, y1), fill=NO if q is d else (0, 0, 0))
    e.rectangle(B(12, 596, 296, 640), fill=(26, 24, 22))              # pare-brise : tableau de bord sombre
    # girouettes a diodes ambre
    for z, t in ((B(78, 280, 215, 312), "集01 北極星駅"), (B(70, 722, 235, 760), "雨01 青空台 循環"), (B(756, 660, 832, 712), "北極星駅")):
        for q in (d, e): q.rectangle(z, fill=(8, 6, 4)); E.ligne(q, t, "dotgothic16-400", z[0] + 12, z[1] + 8, z[2] - 12, z[3] - 8, (255, 128, 20))
    # feux
    for x0, x1 in ((22, 60), (232, 270)): d.rectangle(B(x0, 148, x1, 172), fill=(130, 8, 8)); e.rectangle(B(x0, 150, x1, 170), fill=(255, 14, 8))
    for x0, x1 in ((12, 62), (240, 292)): d.rounded_rectangle(B(x0, 516, x1, 548), 20, fill=(150, 154, 160)); e.rounded_rectangle(B(x0 + 8, 520, x1 - 8, 544), 16, fill=(255, 250, 236))
    for z in (B(120, 76, 175, 104), B(124, 484, 178, 508)): d.rectangle(z, fill=(24, 96, 62)); E.ligne(d, "30-52", "noto-sans-jp-700", z[0] + 8, z[1] + 6, z[2] - 8, z[3] - 6, (240, 240, 236))
    sombre = sum(corps) < 330; ct = (240, 240, 240) if sombre else (40, 46, 60)
    for z in (B(900, 126, 1140, 148), B(640, 566, 860, 586)): E.ligne(d, "青空交通バス", "noto-sans-jp-900", *z, ct)
    for cx, cy in ((700, 64), (1322, 64), (645, 502), (1266, 502)):       # roues
        x, y = cx * K, (800 - cy) * K; R = 72 * K
        for q, c in ((1, (10, 10, 11)), (.80, (22, 22, 23)), (.50, (120, 122, 126)), (.42, (70, 72, 74)), (.2, (130, 132, 134))): d.ellipse((x - R * q, y - R * q, x + R * q, y + R * q), fill=c)
    d.rectangle(B(0, 20, 300, 68), fill=(40, 42, 44)); im.transpose(Image.FLIP_TOP_BOTTOM).save(OUT + f"bus_{nom}_c.png"); em.filter(ImageFilter.GaussianBlur(3)).transpose(Image.FLIP_TOP_BOTTOM).save(OUT + f"bus_{nom}_e.png")
if __name__ == "__main__":
    bus("vert", (236, 232, 208), (60, 142, 84), (74, 158, 92), (52, 120, 72), 1); bus("bleu", (232, 236, 240), (48, 104, 176), (58, 122, 196), (34, 70, 140), 2); bus("rouge", (206, 210, 214), (196, 34, 40), (204, 40, 44), (120, 124, 130), 3); bus("orange", (238, 232, 222), (226, 116, 34), (232, 126, 40), (150, 60, 24), 4)
    o = Image.new("RGB", (1640, 820)); [o.paste(Image.open(OUT + f"bus_{n}_{q}.png").resize((820, 410)), (i % 2 * 820, i // 2 * 410)) for i, (n, q) in enumerate((("vert", "c"), ("vert", "e"), ("bleu", "c"), ("rouge", "c")))]; o.save(RACINE + "tokyo/bus_l.jpg", quality=88)
