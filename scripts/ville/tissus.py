# Dessine noren, lanternes, bandes de menu, affiches, plaque du viaduc (textes inventes, polices OFL)
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from enseignes import *
from scipy.ndimage import gaussian_filter
def grain(im, nom, s=0, f=.10, plis=0):
    r = np.random.default_rng(s); a = np.asarray(im.convert("RGB")).astype(np.float32) / 255; h, w, _ = a.shape; g = gaussian_filter(r.normal(size=(h, w)), 1.1) * 1.6; g2 = gaussian_filter(r.normal(size=(h // 8 + 1, w // 8 + 1)), 5); g2 = np.asarray(Image.fromarray((g2 / g2.std()).astype(np.float32)).resize((w, h), Image.BICUBIC)); m = 1 + g * f * .5 + g2 * f * .8
    if plis: m *= 1 - .35 * plis * (np.abs(np.mgrid[0:h, 0:w][1] / w * plis * 4 % 1 - .5) < .012)
    Image.fromarray((np.clip(a * m[..., None], 0, 1) * 255).astype(np.uint8)).save(OUT + nom + ".png")
# noren : 4 pans
for i, (fond, txt, f, col) in enumerate((((20, 32, 74), "雨やどり", "yuji-boku-400", (236, 230, 214)), ((112, 18, 20), "月見亭", "shippori-mincho-800", (240, 226, 200)), ((226, 218, 198), "酒処", "yuji-syuku-400", (40, 30, 26)))):
    W_, H_ = 1800, 620; im = Image.new("RGB", (W_, H_), fond); d = ImageDraw.Draw(im); n = len(txt); pas = W_ / n
    for j, c in enumerate(txt): ligne(d, c, f, pas * j + 40, 110, pas * (j + 1) - 40, 520, col)
    d.rectangle((0, 0, W_, 26), fill=tuple(int(x * .6) for x in fond)); d.line((0, 585, W_, 585), fill=col, width=5); grain(im, f"noren{i}", i, .16)
# lanterne : bande enroulee (3 repetitions sur le tour)
for i, (fond, txt, col) in enumerate((((214, 26, 16), "酒", (18, 10, 10)), ((236, 222, 190), "祭", (170, 20, 16)), ((214, 26, 16), "やきとり", (250, 236, 210)))):
    im = Image.new("RGB", (1536, 640), fond); d = ImageDraw.Draw(im)
    for j in range(3): (ligne(d, txt, "yuji-boku-400", 512 * j + 90, 130, 512 * j + 422, 510, col, .012, col) if len(txt) == 1 else colonne(d, txt, "yuji-boku-400", 512 * j + 170, 70, 512 * j + 342, 570, col, .012, col))
    a = np.asarray(im).astype(np.float32); y = np.linspace(0, 1, 640)[:, None, None]; a *= 1 - .30 * np.clip(np.cos(y * 2 * math.pi * 17), 0, 1) ** 6; a *= .72 + .28 * np.sin(np.clip(y * 1.05, 0, 1) * math.pi); Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(OUT + f"lanterne{i}.png")
# bandes de menu en papier
im = Image.new("RGB", (2200, 760), (44, 28, 18)); d = ImageDraw.Draw(im); x = 24
for j, t in enumerate(("焼き鳥 百五十円", "枝豆 三百円", "もつ煮 四百円", "刺身盛 八百円", "生ビール 二九〇円", "おでん 二百円", "冷奴 二五〇円", "唐揚げ 四五〇円", "日本酒 四百円", "ホッピー 四百円", "焼魚 六百円", "お茶漬け 三五〇円")):
    im2 = Image.new("RGB", (156, 700), ((240, 230, 200), (244, 238, 220), (236, 214, 150))[j % 3]); d2 = ImageDraw.Draw(im2); a, b = t.split(" "); colonne(d2, a, "yusei-magic-400", 18, 24, 138, 24 + 104 * len(a) * .86, (24, 18, 16), .008, (24, 18, 16)); colonne(d2, b, "yusei-magic-400", 52, 690 - 58 * len(b), 104, 690, (190, 22, 18)); im.paste(im2.rotate(R.uniform(-.8, .8), expand=True, fillcolor=(44, 28, 18), resample=Image.BICUBIC), (x, 26 + R.randint(-6, 6))); x += 181
grain(im, "menu_bandes", 4, .08)
# affiches
def aff(i, fond, items, s=.09): im = Image.new("RGB", (900, 1270), fond); d = ImageDraw.Draw(im); items(im, d); grain(im, f"affiche{i}", 20 + i, s)
def a0(im, d): [d.ellipse((450 - q, 470 - q, 450 + q, 470 + q), outline=(250, 240, 220), width=5) for q in range(60, 420, 34)]; ligne(d, "雨音", "noto-serif-jp-900", 120, 860, 780, 1080, (250, 240, 220)); ligne(d, "LIVE 12.28", "noto-sans-jp-900", 120, 1110, 780, 1200, (240, 90, 40))
def a1(im, d): d.ellipse((170, 130, 730, 690), fill=(236, 70, 40)); [d.rectangle((0, 560 + 44 * q, 900, 572 + 50 * q), fill=(24, 40, 80)) for q in range(6)]; colonne(d, "夜の喫茶", "zen-antique-400", 640, 740, 800, 1230, (24, 40, 80)); ligne(d, "二階", "zen-antique-400", 80, 1060, 380, 1220, (24, 40, 80))
def a2(im, d): d.rectangle((0, 0, 900, 330), fill=RO); ligne(d, "駐輪禁止", "noto-sans-jp-900", 50, 60, 850, 280, BL); d.ellipse((250, 420, 650, 820), outline=RO, width=52); d.line((312, 482, 588, 758), fill=RO, width=48); ligne(d, "自転車を置かないで", "noto-sans-jp-900", 60, 900, 840, 1010, NO); ligne(d, "ください", "noto-sans-jp-900", 220, 1040, 680, 1170, NO)
def a3(im, d): [d.polygon([(450, 640), (450 + 1200 * math.cos(q * math.pi / 12), 640 + 1200 * math.sin(q * math.pi / 12)), (450 + 1200 * math.cos((q + .5) * math.pi / 12), 640 + 1200 * math.sin((q + .5) * math.pi / 12))], fill=(250, 214, 60)) for q in range(24)]; ligne(d, "大売出し", "dela-gothic-one-400", 50, 470, 850, 800, RO, .03, BL); ligne(d, "本日限り", "noto-sans-jp-900", 200, 900, 700, 1030, NO)
aff(0, (22, 30, 58), a0); aff(1, (238, 226, 196), a1); aff(2, (244, 243, 238), a2); aff(3, (246, 150, 30), a3)
# panneau de hauteur limitee et plaque du pont
S = 1024; im = Image.new("RGB", (S, S), (150, 150, 150)); d = ImageDraw.Draw(im); d.ellipse((6, 6, S - 6, S - 6), fill=(196, 16, 22)); d.ellipse((108, 108, S - 108, S - 108), fill=(246, 246, 242)); ligne(d, "3.8m", "noto-sans-jp-900", 170, 380, 854, 660, (20, 40, 120), .02, (20, 40, 120)); d.polygon([(S / 2 - 90, 180), (S / 2 + 90, 180), (S / 2, 300)], fill=(20, 40, 120)); d.polygon([(S / 2 - 90, 844), (S / 2 + 90, 844), (S / 2, 724)], fill=(20, 40, 120)); im.save(OUT + "limite.png")
im = Image.new("RGB", (1500, 460), (244, 243, 236)); d = ImageDraw.Draw(im); d.rectangle((14, 14, 1486, 446), outline=(30, 30, 34), width=9); ligne(d, "雨音架道橋", "noto-sans-jp-900", 90, 50, 1410, 270, (24, 24, 28)); ligne(d, "空頭 3.8m 頭上注意", "noto-sans-jp-900", 150, 290, 1350, 410, (190, 20, 22)); grain(im, "plaque_pont", 9, .10)
