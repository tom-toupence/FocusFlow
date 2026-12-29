# Images des grands ecrans et affiches de la ville (creations originales, polices OFL) : python ecrans_ville.py
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from chemins import RACINE
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
EN = RACINE + "ville/ens/"; TTF = RACINE + "assets/polices/ttf/"; BL = (255, 255, 255)
def champ(h, w, seed, oct=6, base=3):
    r = np.random.default_rng(seed); a = np.zeros((h, w), np.float32); amp = 1
    for o in range(oct): k = base * 2 ** o; s = r.standard_normal((k + 3, int(k * w / h) + 3)).astype(np.float32); a += amp * np.asarray(Image.fromarray(s).resize((w, h), Image.BICUBIC)); amp *= .5
    return a
def deforme(im, dx, dy): h, w = im.shape[:2]; yy, xx = np.mgrid[0:h, 0:w]; return im[np.clip(yy + dy, 0, h - 1).astype(int), np.clip(xx + dx, 0, w - 1).astype(int)]
norm = lambda q: (q - q.mean()) / q.std()
def texte(d, t, police, x, y, h, c, v=False, esp=1.):
    """texte centre ; chiffres et lettres latines viennent du fichier latin de la meme police"""
    F_ = {k: ImageFont.truetype(f"{TTF}{police}-{k}.ttf", h) for k in ("latin", "japanese")}; f = lambda k: F_["latin" if k.isascii() else "japanese"]
    if v:
        for i, k in enumerate(t):       # le trait d'allongement se met debout en ecriture verticale
            if k == "ー": d.rectangle((x - h * .055, y + i * h * esp - h * .36, x + h * .055, y + i * h * esp + h * .36), fill=c)
            else: d.text((x, y + i * h * esp), k, font=f(k), fill=c, anchor="mm")
        return
    L = [f(k).getlength(k) for k in t]; u = x - sum(L) / 2; m = f(t[0]).getbbox("国" if not t.isascii() else "H", anchor="ls") if not t.isascii() and t[0].isascii() is False else F_["latin"].getbbox("H", anchor="ls"); base = y - (m[1] + m[3]) / 2
    for k, l in zip(t, L): d.text((u, base), k, font=f(k), fill=c, anchor="ls"); u += l
def angle():
    """ecran d'angle continu : fluide rose a gauche, turquoise et vert en facade"""
    H, W = 1024, 3072; a, b, c, e = champ(H, W, 31, 6, 2), champ(H, W, 32, 6, 2), champ(H, W, 33, 8, 2), champ(H, W, 34, 8, 3); q = norm(deforme(deforme(c, a * 200, b * 190), b * 110, a * 120)); w = norm(deforme(e, b * 240, a * 190)); fil = np.clip(1 - np.abs(np.sin(q * 5.2 + w * .8)), 0, 1) ** 4
    x = np.linspace(0, 1, W)[None, :]; g = np.clip((x - .30) / .22 + a * .10, 0, 1); f = lambda m, k: m[..., None] * np.array(k, np.float32); d1, d2 = np.clip(.5 + q * .30, 0, 1), np.clip(.45 + w * .30, 0, 1)
    dr = f(d1 ** 2.0, (.01, .30, .42)) + f(np.clip(d1 - .42, 0, 1) ** 1.4 * 2.0, (.05, 1., .82)) + f(d2 ** 3 * (1 - d1 * .5) * 1.0, (.10, .85, .30)) + f(fil * d1 * .9, (.45, 1, .95)) + f(np.clip(d2 - .72, 0, 1) * 1.6, (.95, .12, .50))
    ga = f(d1 ** 2.0, (.40, .02, .30)) + f(np.clip(d1 - .42, 0, 1) ** 1.4 * 2.0, (1., .16, .46)) + f(d2 ** 3 * (1 - d1 * .5) * 1.1, (.10, .30, 1.)) + f(fil * d1 * .9, (1, .62, .80))
    im = dr * g[..., None] + ga * (1 - g[..., None]) + np.array((.003, .008, .02)); r = np.random.default_rng(3)
    for _ in range(900): yy, xx = r.integers(4, H - 4), r.integers(4, W - 4); im[yy - 1:yy + 2, xx - 1:xx + 2] += r.uniform(.2, 1.5) * np.array([[.15, .4, .15], [.4, 1, .4], [.15, .4, .15]])[..., None]
    yy, xx = np.mgrid[0:H, 0:W]; im *= (1 - .60 * np.exp(-((xx - W * .745) / 620) ** 2 - ((yy - H * .5) / 250) ** 2) - .55 * np.exp(-((xx - W * .15) / 330) ** 2 - ((yy - H * .5) / 230) ** 2))[..., None]
    im = Image.fromarray((np.clip(im / (1 + im * .35), 0, 1) ** .5 * 255).astype(np.uint8)); d = ImageDraw.Draw(im); texte(d, "雨音", "noto-serif-jp-900", W * .745, H * .44, 380, BL); texte(d, "AMAOTO RECORDS", "noto-sans-jp-700", W * .745, H * .70, 92, BL); texte(d, "雨音", "noto-serif-jp-900", W * .15, H * .45, 270, BL); texte(d, "NEW ALBUM", "noto-sans-jp-700", W * .15, H * .66, 72, BL); im.save(EN + "ecran_angle.png")
def soda():
    """affiche blanche : bouteille de soda au yuzu"""
    W, H = 900, 1800; yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); im = np.ones((H, W, 3), np.float32) * np.array((.95, .97, 1.)); im *= (1 - .10 * (yy / H))[..., None]
    cx, z0, z1 = 560., 560., 1620.; t = (yy - z0) / (z1 - z0); r = np.interp(t.ravel(), (0, .06, .061, .20, .34, .42, .93, .97, 1), (52, 52, 46, 50, 128, 150, 150, 142, 118)).reshape(H, W) * ((t > 0) & (t < 1)); n = (xx - cx) / np.maximum(r, 1); m = (np.abs(n) < 1) & (r > 5); l = np.clip(1 - np.abs(n) ** 2.6, 0, 1); ref = np.exp(-((n + .55) / .10) ** 2) * .85 + np.exp(-((n - .68) / .05) ** 2) * .5
    liq = np.stack([.05 + .16 * l, .30 + .42 * l, .78 + .20 * l], -1); et = ((t > .50) & (t < .78))[..., None]; liq = liq * (1 - et) + np.stack([.94 * (.45 + .55 * l)] * 3, -1) * et; bo = (t < .06)[..., None]; liq = liq * (1 - bo) + np.array((.06, .16, .55)) * (.4 + .6 * l[..., None]) * bo; liq = np.clip(liq + ref[..., None] * .55 * (1 - et * .7), 0, 1); im = np.where(m[..., None], liq, im)
    om = np.exp(-((xx - cx) / 230) ** 2 - ((yy - 1632) / 22) ** 2)[..., None] * .35 * (~m)[..., None]; im = np.clip(im * (1 - om), 0, 1); im = Image.fromarray((im * 255).astype(np.uint8)); d = ImageDraw.Draw(im); B = (10, 50, 170)
    texte(d, "夜風ソーダ", "noto-sans-jp-900", 190, 330, 230, B, v=True, esp=1.06); texte(d, "夜風", "noto-serif-jp-900", cx, 1190, 130, B); texte(d, "YUZU SODA", "noto-sans-jp-900", cx, 1310, 44, B); texte(d, "0 kcal", "noto-sans-jp-900", cx, 230, 120, B); d.rectangle((0, 1690, W, H), fill=B); texte(d, "NIGHT BREEZE", "noto-sans-jp-900", W / 2, 1745, 72, BL); im.save(EN + "affiche_soda.png")
def lune():
    """ecran bleu nuit : pleine lune sur la mer"""
    H, W = 1080, 1920; yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); hz = 700.; t = np.clip(yy / hz, 0, 1)[..., None]; im = np.array((.006, .02, .10)) * (1 - t) + np.array((.05, .22, .55)) * t; d = np.hypot(xx - 1330, yy - 400); n = champ(H, W, 41, 7, 4); n = (n - n.min()) / (n.max() - n.min())
    im += (np.exp(-np.maximum(d - 210, 0) / 150) * .55)[..., None] * np.array((.45, .75, 1.)); L = np.clip((212 - d) / 3, 0, 1)[..., None]; im = im * (1 - L) + (np.array((1., .97, .86)) * (.72 + .42 * n[..., None])) * L; nu = np.clip(champ(H, W, 42, 6, 2) * .5 + .1, 0, 1) * np.exp(-((yy - 560) / 120) ** 2); im = im * (1 - .55 * nu[..., None]) + nu[..., None] * np.array((.10, .16, .34)) * .5
    v = champ(H, W * 1, 43, 6, 6); q = np.clip((yy - hz) / (H - hz), 0, 1); on = np.sin(np.maximum(yy - hz, 0) ** .62 * 3.1 + v * 1.6 + np.sin(xx / (60 + 240 * q)) * .8); mer = np.stack([.004 + .02 * q, .03 + .05 * q, .12 + .10 * q], -1) + (np.clip(on, 0, 1) ** 3 * np.exp(-((xx - 1330) / (90 + 330 * q)) ** 2))[..., None] * np.array((.95, .95, .85)) + (np.clip(on, 0, 1) ** 6 * .10)[..., None] * np.array((.3, .6, 1.)); im = np.where((yy > hz)[..., None], mer, im)
    im = Image.fromarray((np.clip(im, 0, 1) ** (1 / 1.7) * 255).astype(np.uint8)); d = ImageDraw.Draw(im); texte(d, "夜想曲", "noto-serif-jp-900", 560, 330, 270, BL); texte(d, "NOCTURNE", "noto-sans-jp-700", 560, 540, 104, BL); texte(d, "毎晩22時", "noto-sans-jp-700", 560, 900, 92, BL); im.save(EN + "ecran_lune.png")
def cafe():
    """ecran jaune : cafe de nuit"""
    H, W = 1080, 1920; yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); d = np.hypot(xx - 520, yy - 540) / 1300; im = np.array((1., .74, .10)) * (1 - d)[..., None] + np.array((.93, .30, .03)) * d[..., None]; im = Image.fromarray((np.clip(im, 0, 1) * 255).astype(np.uint8)); d = ImageDraw.Draw(im); BR = (62, 24, 8)
    d.ellipse((190, 210, 850, 870), fill=BL); d.ellipse((235, 255, 805, 825), fill=BR); d.ellipse((255, 275, 785, 805), fill=(112, 52, 20))
    for i, r_ in enumerate((210, 160, 112, 66)): d.ellipse((520 - r_, 540 - r_ + i * 14, 520 + r_, 540 + r_ + i * 14), fill=((236, 200, 150), (112, 52, 20))[i % 2])
    texte(d, "夜行珈琲", "noto-sans-jp-900", 1390, 440, 230, BR); texte(d, "NIGHT COFFEE", "noto-sans-jp-700", 1390, 680, 118, BL); im.save(EN + "ecran_cafe.png")
def rouge():
    W, H = 1400, 1100; im = Image.new("RGB", (W, H), (214, 8, 14)); d = ImageDraw.Draw(im); d.ellipse((W / 2 - 190, 70, W / 2 + 190, 450), fill=BL); d.ellipse((W / 2 - 96, 164, W / 2 + 96, 356), fill=(214, 8, 14)); texte(d, "集中", "noto-sans-jp-900", W / 2, 700, 470, BL); texte(d, "24時間 自習室", "noto-sans-jp-900", W / 2, 1010, 110, BL); im.save(EN + "enseigne_rouge.png")
if __name__ == "__main__":
    angle(); soda(); rouge(); lune(); cafe(); L = [Image.open(EN + n).convert("RGB") for n in ("ecran_angle.png", "affiche_soda.png", "enseigne_rouge.png", "ecran_lune.png")]; o = Image.new("RGB", (2600, 560)); x = 0
    for i in L: i = i.resize((int(i.width * (240 if i.width > 2500 else 540) / i.height), 240 if i.width > 2500 else 540)); o.paste(i, (x, 0)); x += i.width + 8
    o.save("ecrans_ville.jpg", quality=88)
