# Dessine les enseignes : noms inventes, polices OFL. Caissons lumineux avec tubes, joints et salissures
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from chemins import *
import os, math, random, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
T = RACINE + "assets/polices/ttf/"; OUT = RACINE + "ville/ens/"; os.makedirs(OUT, exist_ok=True)
from fontTools.ttLib import TTFont
_c = {}
def cmap(p):
    if p not in _c: _c[p] = set(TTFont(p, lazy=True).getBestCmap())
    return _c[p]
def fo(f, ch, s):
    for sub in ("japanese", "latin"):
        p = f"{T}{f}-{sub}.ttf"
        if os.path.exists(p) and ord(ch) in cmap(p): return ImageFont.truetype(p, int(s))
    return ImageFont.truetype(f"{T}noto-sans-jp-900-japanese.ttf", int(s))
def ligne(d, txt, f, x0, y0, x1, y1, col, ep=0, epc=None, serre=1.0):
    """texte horizontal ajuste dans la boite"""
    s = (y1 - y0) * 1.0
    def larg(s): return sum(fo(f, c, s).getlength(c) for c in txt) * serre
    w = larg(s); s = min(s, s * (x1 - x0) / max(w, 1)); w = larg(s); x = (x0 + x1 - w) / 2; cy = (y0 + y1) / 2
    for c in txt: F = fo(f, c, s); d.text((x, cy), c, font=F, fill=col, anchor="lm", stroke_width=int(ep * s), stroke_fill=epc); x += F.getlength(c) * serre
def colonne(d, txt, f, x0, y0, x1, y1, col, ep=0, epc=None):
    """texte vertical ajuste dans la boite"""
    n = len(txt); s = min((x1 - x0), (y1 - y0) / n / 1.02); pas = (y1 - y0) / n; cx = (x0 + x1) / 2
    for i, c in enumerate(txt):
        F = fo(f, c, s); cy = y0 + pas * (i + .5)
        if c in "ー~〜":
            im = Image.new("L", (int(s * 1.2),) * 2, 0); ImageDraw.Draw(im).text((s * .6, s * .6), c, font=F, fill=255, anchor="mm"); im = im.rotate(90).transpose(Image.FLIP_LEFT_RIGHT); d._image.paste(col, (int(cx - s * .6), int(cy - s * .6)), im)
        else: d.text((cx, cy), c, font=F, fill=col, anchor="mm", stroke_width=int(ep * s), stroke_fill=epc)
def fini(im, nom, seed=0, tubes=0, sale=.12, bord=.35, sens="v"):
    """eclairage inegal d'un caisson : tubes, bords plus sombres, coulures"""
    r = np.random.default_rng(seed); a = np.asarray(im.convert("RGB")).astype(np.float32) / 255; h, w, _ = a.shape; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); u, v = xx / w, yy / h
    e = np.minimum(np.minimum(u, 1 - u) * w, np.minimum(v, 1 - v) * h) / (min(w, h) * .22); m = 1 - bord * np.exp(-e * 2.2)
    if tubes: q = u if sens == "v" else v; m *= .9 + .1 * np.cos(2 * np.pi * (q * tubes - .5)) 
    def bruit(k): s = r.random((max(2, h // k + 2), max(2, w // k + 2))).astype(np.float32); return np.asarray(Image.fromarray(s).resize((w, h), Image.BICUBIC))
    m *= 1 - sale * (bruit(max(8, h // 5)) * .6 + bruit(max(4, h // 26)) * .4)
    c = np.asarray(Image.fromarray(r.random((3, w)).astype(np.float32)).resize((w, h), Image.BICUBIC)); m *= 1 - sale * .8 * np.clip(c - .55, 0, 1) * 2 * v
    a = a * m[..., None]; Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).save(OUT + nom + ".png")
R = random.Random(7)
BL, NO, RO, JA, VE, BU, OR, CY, MA, CR, BN = (250, 248, 240), (18, 16, 18), (205, 22, 26), (252, 204, 26), (14, 128, 84), (20, 62, 158), (240, 116, 18), (26, 168, 200), (206, 34, 118), (250, 236, 206), (74, 34, 20)
# ---------- 1. l'izakaya (remplace les vraies enseignes du scan)
def izakaya():
    im = Image.new("RGB", (3040, 400), BL); d = ImageDraw.Draw(im); d.ellipse((60, 24, 560, 376), fill=JA); ligne(d, "一杯の", "yusei-magic-400", 170, 70, 450, 180, RO); ligne(d, "ごちそう", "yusei-magic-400", 110, 180, 510, 320, RO)
    ligne(d, "雨やどり", "yuji-boku-400", 700, 14, 2060, 386, NO, .014, NO); d.rounded_rectangle((2130, 50, 2620, 350), 26, fill=RO); ligne(d, "酒場", "yuji-boku-400", 2170, 50, 2580, 350, BL, .012, BL); ligne(d, "大通り店", "noto-sans-jp-700", 2690, 270, 2980, 340, NO); fini(im, "iz_enseigne", 1, 9, .1, .25)
    im = Image.new("RGB", (1400, 1024), JA); d = ImageDraw.Draw(im)
    for i in range(40):
        a = i * math.pi / 20; p = [(700 + math.cos(a + k) * 1500, 520 + math.sin(a + k) * 1500) for k in (0, math.pi / 40)]; d.polygon([(700, 520)] + p, fill=(255, 226, 90) if i % 2 else JA)
    ligne(d, "生ビール", "dela-gothic-one-400", 150, 50, 1250, 330, RO, .05, BL); ligne(d, "290円", "dela-gothic-one-400", 80, 330, 1320, 830, RO, .05, BL); ligne(d, "雨の日はもう一杯", "yusei-magic-400", 180, 860, 1220, 985, NO); fini(im, "iz_prix", 2, 6, .08, .2)
    for nom, t, c, f in (("iz_rouge1", "焼鳥煮込", RO, "yuji-boku-400"), ("iz_rouge2", "鍋日本酒", RO, "yuji-boku-400")):
        im = Image.new("RGB", (330, 1024), c); d = ImageDraw.Draw(im); colonne(d, t, f, 40, 40, 290, 984, BL, .015, BL); fini(im, nom, 3, 0, .15, .3)
    im = Image.new("RGB", (420, 1400), BL); d = ImageDraw.Draw(im); d.rectangle((0, 0, 420, 250), fill=JA); ligne(d, "本日", "yusei-magic-400", 60, 40, 360, 210, RO); colonne(d, "雨やどり酒場", "yuji-boku-400", 60, 280, 360, 1360, NO, .012, NO); fini(im, "iz_banniere", 4, 0, .25, .1)
    im = Image.new("RGB", (4000, 170), (16, 14, 14)); d = ImageDraw.Draw(im)
    for k in range(8): ligne(d, ("TSUKIMI", "月見亭")[k % 2], ("noto-sans-jp-900", "yuji-boku-400")[k % 2], 30 + k * 497, 28, 470 + k * 497, 142, (246, 244, 236))
    fini(im, "iz_bandeau", 5, 0, .1, .1)
    im = Image.new("RGB", (1500, 740), (252, 226, 182)); d = ImageDraw.Draw(im); ligne(d, "月見亭", "yuji-boku-400", 120, 90, 1280, 650, NO, .02, NO); d.rounded_rectangle((1330, 470, 1430, 640), 12, fill=RO); colonne(d, "居酒", "yuji-boku-400", 1340, 480, 1420, 630, BL); fini(im, "iz_panneau", 6, 0, .15, .55)
    im = Image.new("RGB", (560, 1024), (240, 242, 246)); d = ImageDraw.Draw(im); d.rectangle((0, 0, 560, 1024), outline=NO, width=18)
    for k, (a, pr) in enumerate((("枝豆", "280"), ("焼鳥", "150"), ("煮込", "390"), ("刺身", "580"), ("冷奴", "260"), ("おでん", "420"))): ligne(d, a, "yusei-magic-400", 40, 170 + k * 130, 300, 270 + k * 130, NO); ligne(d, pr + "円", "noto-sans-jp-900", 330, 180 + k * 130, 520, 262 + k * 130, RO)
    ligne(d, "お品書き", "yuji-boku-400", 60, 34, 500, 150, NO); fini(im, "iz_menu", 7, 0, .1, .25)
def divers():
    im = Image.new("RGB", (512, 160), (4, 4, 6)); d = ImageDraw.Draw(im); ligne(d, "空車", "dotgothic16-400", 90, 10, 422, 150, (255, 60, 30)); im.save(OUT + "taxi_libre.png")
    im = Image.new("RGB", (512, 200), (255, 244, 214)); d = ImageDraw.Draw(im); ligne(d, "TAXI", "noto-sans-jp-900", 70, 30, 442, 170, (20, 40, 120)); im.save(OUT + "taxi_toit.png")
    im = Image.new("L", (1024, 2600), 0); d = ImageDraw.Draw(im); colonne(d, "止まれ", "noto-sans-jp-900", 90, 40, 934, 2560, 255); im.save(OUT + "sol_stop.png")
    # dalles podotactiles 30 x 30 cm : 5 x 5 plots
    n = 1024; yy, xx = np.mgrid[0:n, 0:n] / n; u, v = (xx * 5) % 1 - .5, (yy * 5) % 1 - .5; r = np.hypot(u, v); h = np.clip((.30 - r) / .09, 0, 1); h = h * h * (3 - 2 * h); j = np.minimum.reduce([xx, 1 - xx, yy, 1 - yy]); h = h * .8 + .2 * np.clip(j / .012, 0, 1); Image.fromarray((h * 255).astype(np.uint8)).save(OUT + "podo_h.png")
    # ondes de pluie sur les flaques : carte de normales, 2 m x 2 m, raccordable
    r_ = np.random.default_rng(3); n = 2048; H = np.zeros((n, n), np.float32); yy, xx = np.mgrid[0:n, 0:n].astype(np.float32)
    for _ in range(150):
        cx, cy, R, a = r_.random() * n, r_.random() * n, r_.uniform(12, 95), r_.uniform(.3, 1); k = int(R + 40); xs = (np.arange(-k, k) + int(cx)) % n; ys = (np.arange(-k, k) + int(cy)) % n; dd = np.hypot(*np.meshgrid(np.arange(-k, k), np.arange(-k, k))); w = np.exp(-((dd - R) / 9) ** 2) * np.sin((dd - R) / 3.2) + .55 * np.exp(-((dd - R * .62) / 7) ** 2) * np.sin((dd - R * .62) / 3); H[np.ix_(ys, xs)] += (w * a * (1 - R / 130)).astype(np.float32)
    gx, gy = np.roll(H, -1, 1) - np.roll(H, 1, 1), np.roll(H, -1, 0) - np.roll(H, 1, 0); N_ = np.dstack([-gx * .9, gy * .9, np.ones_like(H)]); N_ /= np.linalg.norm(N_, axis=2, keepdims=True); Image.fromarray(((N_ * .5 + .5) * 255).astype(np.uint8)).save(OUT + "ondes_n.png"); print("divers")
# ---------- 2. enseignes verticales en saillie
V = [("自習室集中", "noto-sans-jp-900", BL, BU, JA), ("珈琲", "kaisei-decol-700", BN, CR, None), ("ラーメン北極星", "reggae-one-400", RO, BL, JA), ("居酒屋", "yuji-boku-400", BL, NO, RO), ("カラオケ", "dela-gothic-one-400", MA, BL, CY), ("寿司", "yuji-boku-400", BU, BL, None), ("麻雀", "noto-serif-jp-900", VE, BL, None), ("整体", "noto-sans-jp-900", BL, VE, VE), ("ホテル夕凪", "noto-serif-jp-900", (40, 18, 74), BL, MA), ("餃子", "potta-one-400", JA, RO, None), ("薬", "noto-sans-jp-900", BL, RO, VE), ("占い", "shippori-mincho-800", (56, 14, 88), JA, None), ("古本三日月", "zen-antique-400", CR, BN, BN), ("焼肉", "dela-gothic-one-400", NO, OR, RO), ("歯科", "noto-sans-jp-900", BL, CY, CY), ("酒場夜ふかし", "yusei-magic-400", BL, RO, None), ("レコード", "rocknroll-one-400", NO, CY, MA), ("うどん", "yuji-boku-400", CR, BU, None), ("喫茶灯台", "kaisei-decol-700", VE, CR, None), ("英会話", "noto-sans-jp-900", OR, BL, None), ("天ぷら", "yuji-boku-400", BL, OR, None), ("サウナ", "mochiy-pop-one-400", RO, BL, None), ("時計店", "noto-serif-jp-900", BL, NO, RO), ("バー青猫", "zen-antique-400", (12, 22, 60), (150, 205, 255), None), ("そば", "yuji-boku-400", NO, BL, None), ("ビリヤード", "dela-gothic-one-400", VE, JA, None), ("花", "yuji-boku-400", BL, MA, None), ("囲碁将棋", "noto-serif-jp-900", BL, NO, None)]
def verticales():
    for i, (t, f, fond, c, acc) in enumerate(V):
        n = len(t); h = 2048; w = 420 if n >= 4 else 560 if n == 3 else 720 if n == 2 else 900; im = Image.new("RGB", (w, h), fond); d = ImageDraw.Draw(im); haut = 0
        if acc:
            if i % 3 == 0: d.rectangle((0, 0, w, 210), fill=acc); ligne(d, f"{R.choice('23456')}F", "noto-sans-jp-900", 60, 40, w - 60, 175, BL if acc != JA else NO); haut = 220
            elif i % 3 == 1: d.rectangle((0, h - 190, w, h), fill=acc); ligne(d, R.choice(["営業中", "24時間", "朝5時まで"]), "noto-sans-jp-900", 40, h - 160, w - 40, h - 30, BL if acc != JA else NO)
            else: d.rectangle((14, 14, w - 14, h - 14), outline=acc, width=16)
        colonne(d, t, f, w * .13, haut + 70, w * .87, h - (230 if acc and i % 3 == 1 else 70), c, .012, c); fini(im, f"v{i:02d}", 20 + i, 2 if w < 600 else 3, .16, .38)
    print(len(V), "verticales")
# ---------- 3. panneaux horizontaux (un par etage) et devantures
HZ = [("自習室 集中 24時間", "noto-sans-jp-900", BU, BL), ("ラーメン北極星", "reggae-one-400", RO, JA), ("喫茶 灯台", "kaisei-decol-700", BN, CR), ("カラオケ 銀河", "dela-gothic-one-400", MA, BL), ("居酒屋 夜ふかし", "yuji-boku-400", BL, NO), ("本 三日月書房", "noto-serif-jp-900", BL, VE), ("サウナ 夕凪", "mochiy-pop-one-400", OR, BL), ("レコード 雨音", "rocknroll-one-400", NO, CY), ("焼肉 青空", "dela-gothic-one-400", NO, OR), ("薬 くすり", "noto-sans-jp-900", BL, RO), ("古着 つばめ", "potta-one-400", JA, NO), ("英会話 みなと", "noto-sans-jp-900", CY, BL), ("餃子とビール", "yusei-magic-400", JA, RO), ("ギャラリー 椿", "shippori-mincho-800", (238, 238, 242), NO), ("ダーツ&バー 青猫", "rocknroll-one-400", (14, 18, 52), (120, 210, 255)), ("時計 修理", "noto-serif-jp-900", BL, BU)]
def horizontales():
    for i, (t, f, fond, c) in enumerate(HZ): im = Image.new("RGB", (2048, 360), fond); d = ImageDraw.Draw(im); ligne(d, t, f, 90, 40, 1958, 320, c, .01, c); fini(im, f"h{i:02d}", 60 + i, 8, .14, .3)
    print(len(HZ), "horizontales")
# ---------- 4. ecrans geants
def champ(h, w, seed, oct=6, base=3):
    r = np.random.default_rng(seed); a = np.zeros((h, w), np.float32); amp = 1
    for o in range(oct): k = base * 2 ** o; s = r.standard_normal((k + 3, int(k * w / h) + 3)).astype(np.float32); a += amp * np.asarray(Image.fromarray(s).resize((w, h), Image.BICUBIC)); amp *= .5
    return a
def deforme(im, dx, dy):
    h, w = im.shape[:2]; yy, xx = np.mgrid[0:h, 0:w]; return im[np.clip(yy + dy, 0, h - 1).astype(int), np.clip(xx + dx, 0, w - 1).astype(int)]
def ecrans():
    H, W = 1080, 1920; a, b, c = champ(H, W, 5), champ(H, W, 6), champ(H, W, 8, 7, 2); q = deforme(deforme(c, a * 170, b * 170), b * 90, a * 90); q = (q - q.min()) / (q.max() - q.min()); fil = 1 - np.abs(np.sin(q * 26 + a * 1.4)); fil = np.clip(fil, 0, 1) ** 3
    pal = np.array([[2, 6, 30], [6, 40, 110], [10, 130, 190], [70, 225, 235], [235, 90, 190], [255, 190, 235]], np.float32) / 255; t = np.clip((q - .18) / .66, 0, .999) * 5; i = t.astype(int); f = (t - i)[..., None]; col = pal[i] * (1 - f) + pal[i + 1] * f; col = col * (.55 + .9 * fil[..., None]) + fil[..., None] ** 6 * .35
    im = Image.fromarray((np.clip(col, 0, 1) * 255).astype(np.uint8)); im.save(OUT + "ecran_fluide.png")
    g = np.linspace(0, 1, W)[None, :] * .6 + np.linspace(0, 1, H)[:, None] * .4; p2 = np.array([[255, 86, 60], [250, 40, 120], [120, 30, 200]], np.float32) / 255; t = np.clip(g, 0, .999) * 2; i = t.astype(int); f = (t - i)[..., None]; col = p2[i] * (1 - f) + p2[i + 1] * f; im = Image.fromarray((col * 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    for k in range(9): r = 90 + k * 78; d.ellipse((1330 - r, 560 - r, 1330 + r, 560 + r), outline=(255, 230, 220), width=5 if k % 2 else 12)
    ligne(d, "雨の日は、", "dela-gothic-one-400", 90, 180, 1000, 420, BL); ligne(d, "音楽を。", "dela-gothic-one-400", 90, 440, 860, 700, BL); ligne(d, "AMAOTO RADIO 24H", "noto-sans-jp-900", 96, 860, 900, 950, BL); im.save(OUT + "ecran_radio.png")
    im = Image.new("RGB", (1080, 1920), (4, 60, 66)); yy, xx = np.mgrid[0:1920, 0:1080]; z = np.exp(-((xx - 540) ** 2 + (yy - 820) ** 2) / 420 ** 2)[..., None]; col = np.array([4, 60, 66]) * (1 - z) + np.array([170, 255, 236]) * z; im = Image.fromarray(col.astype(np.uint8)); d = ImageDraw.Draw(im); colonne(d, "夜のお茶", "zen-antique-400", 330, 180, 750, 1560, (8, 40, 44), .01, (8, 40, 44)); ligne(d, "YORU TEA", "noto-sans-jp-900", 200, 1660, 880, 1790, BL); im.save(OUT + "ecran_the.png")
    print("ecrans")
def nebuleuse():
    H, W = 1080, 1920; a, b, c, e = champ(H, W, 21, 6, 2), champ(H, W, 22, 6, 2), champ(H, W, 23, 7, 2), champ(H, W, 24, 7, 3); q = deforme(deforme(c, a * 210, b * 210), b * 120, a * 120); q = (q - q.mean()) / q.std(); w = deforme(e, b * 260, a * 200); w = (w - w.mean()) / w.std()
    d1 = np.clip(.5 + q * .28, 0, 1); d2 = np.clip(.45 + w * .30, 0, 1); f = lambda x, c_: x[..., None] * np.array(c_, np.float32); im = f(d1 ** 2.2, (.02, .34, .62)) + f(np.clip(d1 - .45, 0, 1) ** 1.6 * 1.9, (.10, .95, 1.0)) + f(d2 ** 3 * (1 - d1 * .6) * 1.5, (.95, .10, .46)) + f(np.clip(d2 * d1 - .42, 0, 1) * 2.6, (1, .72, .35)); im += np.array((.004, .012, .05)); r = np.random.default_rng(2)
    for _ in range(420): y, x = r.integers(4, H - 4), r.integers(4, W - 4); s_ = r.uniform(.2, 1.4); im[y - 1:y + 2, x - 1:x + 2] += s_ * np.array([[.15, .4, .15], [.4, 1, .4], [.15, .4, .15]])[..., None]
    yy, xx = np.mgrid[0:H, 0:W]; im *= (1 - .55 * np.exp(-((xx - W * .5) / 620) ** 2 - ((yy - H * .52) / 230) ** 2))[..., None]; im = Image.fromarray((np.clip(im / (1 + im * .35), 0, 1) ** (1 / 2.0) * 255).astype(np.uint8)); d = ImageDraw.Draw(im); ligne(d, "雨音", "noto-serif-jp-900", 560, 300, 1360, 660, (255, 255, 255), 0, None, 1.12); ligne(d, "AMAOTO RECORDS", "noto-sans-jp-700", 620, 700, 1300, 780, (255, 255, 255)); im.save(OUT + "ecran_fluide.png")
    if not os.path.exists(RACINE + "ville/vues_int.npz"): return print("nebuleuse")          # la suite sert aux panoramas d'interieur, facultatifs
    z = np.load(RACINE + "ville/vues_int.npz"); D = dict(zip(z["noms"].tolist(), z["v"].astype(np.float32)))
    for i, k in enumerate(("warm_restaurant_night:5", "colorful_studio:4", "comfy_cafe:6", "warm_bar:3", "decor_shop:2", "christmas_photo_studio_04:4", "warm_restaurant_night:2", "wooden_lounge:3")): v = np.clip(D[k] / 1.5, 0, 1) ** (1 / 2.2); Image.fromarray((v * 255).astype(np.uint8)).resize((640, 640), Image.LANCZOS).save(OUT + f"int{i}.png")
    for i, (t, sous, f, fond, col) in enumerate((("らーめん 三日月", "味噌 塩 醤油", "reggae-one-400", RO, BL), ("喫茶 雨やどり", "2F 夜カフェ", "kaisei-decol-700", (22, 66, 60), CR))): im = Image.new("RGB", (2600, 960), fond); d = ImageDraw.Draw(im); d.rectangle((0, 0, 2600, 70), fill=JA if i == 0 else CR); d.rectangle((0, 890, 2600, 960), fill=JA if i == 0 else CR); ligne(d, t, f, 120, 130, 2480, 640, col, .012, col); ligne(d, sous, "noto-sans-jp-900", 700, 680, 1900, 850, JA if i == 0 else CR); fini(im, f"angle{i}", 90 + i, 7, .16, .3)
    print("nebuleuse")
if __name__ == "__main__":
    for f in sys.argv[1:]: globals()[f]()
