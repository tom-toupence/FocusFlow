# Outils d'enseignes (texte ajuste, polices OFL, noms inventes) et premieres images : python enseignes.py fluide affiches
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
BL, NO, RO, JA, VE, BU, OR, CY, MA, CR, BN = (250, 248, 240), (18, 16, 18), (205, 22, 26), (252, 204, 26), (14, 128, 84), (20, 62, 158), (240, 116, 18), (26, 168, 200), (206, 34, 118), (250, 236, 206), (74, 34, 20)
def champ(h, w, seed, oct=6, base=3):
    r = np.random.default_rng(seed); a = np.zeros((h, w), np.float32); amp = 1
    for o in range(oct): k = base * 2 ** o; s = r.standard_normal((k + 3, int(k * w / h) + 3)).astype(np.float32); a += amp * np.asarray(Image.fromarray(s).resize((w, h), Image.BICUBIC)); amp *= .5
    return a
def deforme(im, dx, dy):
    h, w = im.shape[:2]; yy, xx = np.mgrid[0:h, 0:w]; return im[np.clip(yy + dy, 0, h - 1).astype(int), np.clip(xx + dx, 0, w - 1).astype(int)]
def fluide():
    """image d'encre pour l'ecran du grand mur"""
    H, W = 1080, 1920; a, b, c, e = champ(H, W, 21, 6, 2), champ(H, W, 22, 6, 2), champ(H, W, 23, 7, 2), champ(H, W, 24, 7, 3); q = deforme(deforme(c, a * 210, b * 210), b * 120, a * 120); q = (q - q.mean()) / q.std(); w = deforme(e, b * 260, a * 200); w = (w - w.mean()) / w.std()
    d1 = np.clip(.5 + q * .28, 0, 1); d2 = np.clip(.45 + w * .30, 0, 1); f = lambda x, c_: x[..., None] * np.array(c_, np.float32); im = f(d1 ** 2.2, (.02, .34, .62)) + f(np.clip(d1 - .45, 0, 1) ** 1.6 * 1.9, (.10, .95, 1.0)) + f(d2 ** 3 * (1 - d1 * .6) * 1.5, (.95, .10, .46)) + f(np.clip(d2 * d1 - .42, 0, 1) * 2.6, (1, .72, .35)); im += np.array((.004, .012, .05)); r = np.random.default_rng(2)
    for _ in range(420): y, x = r.integers(4, H - 4), r.integers(4, W - 4); s_ = r.uniform(.2, 1.4); im[y - 1:y + 2, x - 1:x + 2] += s_ * np.array([[.15, .4, .15], [.4, 1, .4], [.15, .4, .15]])[..., None]
    yy, xx = np.mgrid[0:H, 0:W]; im *= (1 - .55 * np.exp(-((xx - W * .5) / 620) ** 2 - ((yy - H * .52) / 230) ** 2))[..., None]; im = Image.fromarray((np.clip(im / (1 + im * .35), 0, 1) ** (1 / 2.0) * 255).astype(np.uint8)); d = ImageDraw.Draw(im); ligne(d, "雨音", "noto-serif-jp-900", 560, 300, 1360, 660, (255, 255, 255), 0, None, 1.12); ligne(d, "AMAOTO RECORDS", "noto-sans-jp-700", 620, 700, 1300, 780, (255, 255, 255)); im.save(OUT + "ecran_fluide.png")
def affiches():
    """petites affiches : concert, cafe, stationnement, soldes"""
    from scipy.ndimage import gaussian_filter
    def grain(im, nom, s, f=.09):
        r = np.random.default_rng(s); a = np.asarray(im.convert("RGB")).astype(np.float32) / 255; h, w, _ = a.shape; g = gaussian_filter(r.normal(size=(h, w)), 1.1) * 1.6; g2 = gaussian_filter(r.normal(size=(h // 8 + 1, w // 8 + 1)), 5); g2 = np.asarray(Image.fromarray((g2 / g2.std()).astype(np.float32)).resize((w, h), Image.BICUBIC)); m = 1 + g * f * .5 + g2 * f * .8; Image.fromarray((np.clip(a * m[..., None], 0, 1) * 255).astype(np.uint8)).save(OUT + nom + ".png")
    def aff(i, fond, items): im = Image.new("RGB", (900, 1270), fond); d = ImageDraw.Draw(im); items(im, d); grain(im, f"affiche{i}", 20 + i)
    def a0(im, d): [d.ellipse((450 - q, 470 - q, 450 + q, 470 + q), outline=(250, 240, 220), width=5) for q in range(60, 420, 34)]; ligne(d, "雨音", "noto-serif-jp-900", 120, 860, 780, 1080, (250, 240, 220)); ligne(d, "LIVE 12.28", "noto-sans-jp-900", 120, 1110, 780, 1200, (240, 90, 40))
    def a1(im, d): d.ellipse((170, 130, 730, 690), fill=(236, 70, 40)); [d.rectangle((0, 560 + 44 * q, 900, 572 + 50 * q), fill=(24, 40, 80)) for q in range(6)]; colonne(d, "夜の喫茶", "zen-antique-400", 640, 740, 800, 1230, (24, 40, 80)); ligne(d, "二階", "zen-antique-400", 80, 1060, 380, 1220, (24, 40, 80))
    def a2(im, d): d.rectangle((0, 0, 900, 330), fill=RO); ligne(d, "駐輪禁止", "noto-sans-jp-900", 50, 60, 850, 280, BL); d.ellipse((250, 420, 650, 820), outline=RO, width=52); d.line((312, 482, 588, 758), fill=RO, width=48); ligne(d, "自転車を置かないで", "noto-sans-jp-900", 60, 900, 840, 1010, NO); ligne(d, "ください", "noto-sans-jp-900", 220, 1040, 680, 1170, NO)
    def a3(im, d): [d.polygon([(450, 640), (450 + 1200 * math.cos(q * math.pi / 12), 640 + 1200 * math.sin(q * math.pi / 12)), (450 + 1200 * math.cos((q + .5) * math.pi / 12), 640 + 1200 * math.sin((q + .5) * math.pi / 12))], fill=(250, 214, 60)) for q in range(24)]; ligne(d, "大売出し", "dela-gothic-one-400", 50, 470, 850, 800, RO, .03, BL); ligne(d, "本日限り", "noto-sans-jp-900", 200, 900, 700, 1030, NO)
    aff(0, (22, 30, 58), a0); aff(1, (238, 226, 196), a1); aff(2, (244, 243, 238), a2); aff(3, (246, 150, 30), a3)
if __name__ == "__main__":
    for f in sys.argv[1:]: globals()[f]()
