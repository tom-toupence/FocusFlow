# Marquage au sol (passages pietons, lignes, STOP) : une grande carte vue de dessus, x de -24 a 48 m, y de -30 a 14 m
import math, numpy as np
from PIL import Image, ImageDraw, ImageFont
W, H = 8192, 5006; x0, x1, y0, y1 = -24, 48, -30, 14; k = W / (x1 - x0); im = Image.new("L", (W, H), 0); d = ImageDraw.Draw(im); P = lambda p: ((p[0] - x0) * k, (y1 - p[1]) * k)
b = math.radians(-28); S = (math.cos(b), math.sin(b)); T = (-S[1], S[0]); st = lambda s, t: (S[0] * s + T[0] * t, -1.9 + S[1] * s + T[1] * t)
poly = lambda pts, v=255: d.polygon([P(p) for p in pts], fill=v)
for i in range(16): x = -22.6 + i * .9; poly([(x, 1.75), (x + .45, 1.75), (x + .45, 5.95), (x, 5.95)])                                      # grand passage : bandes paralleles a y
c = (-1.9, -.65)
for i in range(6): q = -1.95 + i * .78; cc = (c[0] + T[0] * q, c[1] + T[1] * q); poly([(cc[0] + S[0] * a + T[0] * e, cc[1] + S[1] * a + T[1] * e) for a, e in ((-1.65, -.21), (1.65, -.21), (1.65, .21), (-1.65, .21))])   # petit passage
poly([st(3.3, -.35), st(3.65, -.35), st(3.65, 2.45), st(3.3, 2.45)])                                                                       # ligne d'arret de la petite rue
for t in (2.28, -.12): poly([st(4.4, t), st(51, t), st(51, t + .13), st(4.4, t + .13)])                                                    # rives
for a, e in (((-15.1, -29), (-15.1, .4)), ((-15.1, 7.3), (-15.1, 13.8))): poly([(a[0] - .075, a[1]), (a[0] + .075, a[1]), (e[0] + .075, e[1]), (e[0] - .075, e[1])])
poly([(-21.6, .15), (-15.3, .15), (-15.3, .6), (-21.6, .6)]); poly([(-9.15, -29), (-9.0, -29), (-9.0, -4.5), (-9.15, -4.5)])
sig = Image.open("ens/sol_stop.png"); w, h = int(1.7 * k), int(3.6 * k); sig = sig.resize((w, h)); g = Image.new("L", (int(math.hypot(w, h)) + 4,) * 2, 0); g.paste(sig, ((g.width - w) // 2, (g.height - h) // 2)); g = g.rotate(90 - 28 + 180 + 180, resample=Image.BICUBIC)
px, py = P(st(7.2, 1.05)); im.paste(255, (int(px - g.width / 2), int(py - g.height / 2)), g); im.save("ens/marquage.png"); print("ok", im.size)
