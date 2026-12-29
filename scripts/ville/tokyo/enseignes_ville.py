# Planches d'enseignes de la ville : noms inventes, polices OFL. 3 atlas (bandeaux, verticales, panneaux) + palette de diodes
import os, sys, random; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from enseignes import *
OUT = RACINE + "tokyo/tex/"; R = random.Random(21)
NOMS = "夕凪 夜ふかし 雨やどり 北極星 三日月 青空 銀河 灯台 つばめ 椿 青猫 みなと 雨音 流星 夜汽車 こもれび 群青 白夜 朝顔 時雨 風待ち 水無月 千鳥 鈴音 深海 星屑 蛍火 東雲 霧笛 海月 綿雲 花曇 山猫 夜想 雪洞 風鈴 石畳 琥珀 藍色 遠雷".split()
ROM = "YUNAGI YOFUKASHI AMAYADORI HOKUSEI MIKAZUKI AOZORA GINGA TODAI TSUBAME TSUBAKI AONEKO MINATO AMAOTO RYUSEI YOGISHA KOMOREBI GUNJO BYAKUYA ASAGAO SHIGURE KAZEMACHI MINAZUKI CHIDORI SUZUNE SHINKAI HOSHIKUZU HOTARUBI SHINONOME MUTEKI KURAGE WATAGUMO HANAGUMORI YAMANEKO YASO BONBORI FURIN ISHIDATAMI KOHAKU AIIRO ENRAI".split()
SA, DE, DO, RG, KA, YU, YB, MO, PO, SH, RO1, ZE, DG = "noto-sans-jp-900 dela-gothic-one-400 noto-serif-jp-900 reggae-one-400 kaisei-decol-700 yusei-magic-400 yuji-boku-400 mochiy-pop-one-400 potta-one-400 shippori-mincho-800 rocknroll-one-400 zen-antique-400 dotgothic16-400".split()
PU, MAR = (92, 34, 140), (110, 20, 34); GRC = (226, 228, 230)
# categorie, polices, couples (fond, texte, accent)
TY = [("個室居酒屋", (YB, YU), ((BL, NO, RO), (NO, JA, RO), (RO, BL, JA))), ("居酒屋", (YB, PO), ((RO, BL, NO), (BL, RO, NO), (NO, BL, RO))), ("焼肉", (DE, YB), ((NO, OR, RO), (RO, BL, NO), (JA, RO, NO))), ("焼鳥", (YB, PO), ((RO, BL, JA), (CR, RO, NO))), ("寿司", (YB, ZE), ((BU, BL, RO), (BL, BU, RO))), ("ラーメン", (RG, DE), ((RO, JA, BL), (JA, RO, NO), (NO, BL, RO))), ("つけ麺", (YB, RG), ((NO, BL, RO), (CR, NO, RO))), ("うどん", (YB,), ((CR, BU, BU), (BL, BU, RO))), ("カレー", (PO, MO), ((JA, BN, RO), (OR, BL, BN))), ("餃子", (PO, DE), ((JA, RO, NO), (RO, JA, BL))), ("韓国料理", (SA, MO), ((MA, BL, JA), (BL, RO, BU))), ("鉄板焼", (YB,), ((NO, CR, OR),)), ("もつ鍋", (YU, YB), ((RO, BL, JA), (BL, NO, RO))), ("天ぷら", (YB, ZE), ((CR, NO, RO),)), ("喫茶", (KA, SH), ((BN, CR, JA), (VE, CR, CR), (CR, BN, BN))), ("カフェ", (MO, RO1), ((BL, VE, VE), (BN, CR, OR), (CY, BL, BL))), ("ダイニングバー", (RO1, SH), ((NO, JA, MA), (PU, BL, CY))), ("カラオケ", (DE, PO), ((MA, BL, JA), (BU, JA, RO), (JA, MA, BU), (BL, RO, BU))), ("ダーツ&ビリヤード", (RO1,), ((NO, CY, MA), (BU, BL, JA))), ("まんが喫茶", (MO, SA), ((JA, BU, RO), (OR, BL, BL))), ("自習室", (SA,), ((BU, BL, JA), (BL, BU, BU), (VE, BL, BL))), ("英会話", (SA,), ((CY, BL, BL), (BL, BU, RO), (JA, BU, BU))), ("美容室", (SH, KA), ((GRC, NO, NO), (NO, BL, BL))), ("ネイルサロン", (KA, MO), (((250, 214, 226), MA, MA),)), ("めがね", (SA, RO1), ((RO, BL, BL), (BL, NO, RO))), ("コンタクト", (SA,), ((BL, CY, CY), (CY, BL, BL))), ("歯科", (SA,), ((BL, CY, CY), (BL, VE, VE))), ("皮膚科", (SA,), ((BL, MA, MA), (BL, BU, BU))), ("クリニック", (SA,), ((BL, VE, VE), (GRC, BU, BU))), ("整体", (SA, YB), ((BL, VE, VE), (VE, BL, BL))), ("くすり", (SA, MO), ((RO, BL, JA), (JA, RO, BU), (BL, RO, VE))), ("占い", (SH,), ((PU, JA, JA),)), ("サウナ", (MO, DE), ((OR, BL, BL), (RO, BL, BL))), ("ホテル", (DO, SH), (((40, 18, 74), BL, JA), (BL, MAR, MAR), (BU, BL, BL))), ("古着", (PO, RO1), ((JA, NO, NO), (NO, BL, OR))), ("靴のみせ", (SA, RO1), ((BL, NO, RO), (RO, BL, BL))), ("書店", (DO, ZE), ((BL, VE, VE), (VE, BL, BL))), ("レコード", (RO1, DG), ((NO, CY, MA), (BL, NO, RO))), ("楽器", (DO,), ((NO, JA, JA), (BL, NO, OR))), ("時計修理", (DO,), ((BL, BU, BU),)), ("チケット", (SA,), ((JA, RO, NO), (BL, RO, BU))), ("スマホ修理", (SA,), ((OR, BL, BL), (BL, BU, OR))), ("旅行センター", (SA,), ((BU, BL, JA), (CY, BL, BL))), ("不動産", (SA,), ((VE, BL, JA), (BL, VE, OR))), ("ゲーム", (DE, DG), ((RO, BL, JA), (BU, BL, RO), (NO, JA, CY))), ("写真館", (SH,), ((BL, NO, RO),)), ("花", (KA, YB), (((232, 244, 226), VE, MA),)), ("画廊", (SH,), ((GRC, NO, NO),)), ("ヨガ", (KA, MO), (((236, 240, 220), VE, OR),)), ("ジム24", (DE, SA), ((NO, JA, JA), (RO, BL, BL))), ("学習塾", (SA,), ((BL, BU, RO), (BU, BL, JA))), ("音楽教室", (RO1, KA), ((BL, BU, MA), (CY, BL, JA)))]
SOUS = {"居": ("飲み放題 朝5時まで", "全席個室", "旬の地酒"), "焼": ("炭火", "食べ放題", "国産"), "カラ": ("24時間営業", "学割", "最新機種"), "自": ("24時間 無料体験", "集中できる席"), "歯": ("予約 夜9時まで",), "く": ("処方せん受付", "免税"), "ホ": ("ご休憩 ご宿泊",), "喫": ("珈琲と音楽", "夜カフェ")}
def tirage(k):
    i = k % len(NOMS); t = TY[(k * 7 + k // 52) % len(TY)]; c = t[2][(k // 5) % len(t[2])]; return NOMS[(i * 3 + k // 40) % 40], ROM[(i * 3 + k // 40) % 40], t[0], t[1][k % len(t[1])], c
def logo(d, x, y, r, c, fond, k):
    q = k % 6
    if q == 0: d.ellipse((x - r, y - r, x + r, y + r), fill=c); d.ellipse((x - r * .45, y - r, x + r * 1.3, y + r * .7), fill=fond)
    elif q == 1: d.ellipse((x - r, y - r, x + r, y + r), outline=c, width=int(r * .28)); d.line((x, y, x, y - r * .6), fill=c, width=int(r * .2)); d.line((x, y, x + r * .5, y), fill=c, width=int(r * .2))
    elif q == 2: d.polygon([(x + r * math.cos(a * math.pi / 5 - math.pi / 2) * (1 if a % 2 == 0 else .42), y + r * math.sin(a * math.pi / 5 - math.pi / 2) * (1 if a % 2 == 0 else .42)) for a in range(10)], fill=c)
    elif q == 3: [d.ellipse((x + r * .55 * math.cos(a) - r * .42, y + r * .55 * math.sin(a) - r * .42, x + r * .55 * math.cos(a) + r * .42, y + r * .55 * math.sin(a) + r * .42), fill=c) for a in [i * 2 * math.pi / 5 - 1.57 for i in range(5)]]
    elif q == 4: d.rounded_rectangle((x - r, y - r, x + r, y + r), int(r * .3), fill=c); d.rectangle((x - r * .5, y - r * .12, x + r * .5, y + r * .12), fill=fond); d.rectangle((x - r * .12, y - r * .5, x + r * .12, y + r * .5), fill=fond)
    else: d.polygon([(x - r, y + r * .8), (x - r * .2, y - r * .8), (x + r * .3, y + r * .1), (x + r * .5, y - r * .2), (x + r, y + r * .8)], fill=c)
def usure(a, r, tubes, vert):
    """tubes, bords et salissures d'un caisson"""
    h, w = a.shape[:2]; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); u, v = xx / w, yy / h; e = np.minimum(np.minimum(u, 1 - u) * w, np.minimum(v, 1 - v) * h) / (min(w, h) * .25); m = 1 - r.uniform(.15, .45) * np.exp(-e * 2.2); q = u if vert else v; m *= .92 + .08 * np.cos(2 * np.pi * (q * tubes - .5)); s = np.random.default_rng(int(r.random() * 1e6)).random((max(2, h // 60 + 2), max(2, w // 60 + 2))).astype(np.float32); m *= 1 - .22 * np.asarray(Image.fromarray(s).resize((w, h), Image.BICUBIC))
    if r.random() < .16: k = r.uniform(0, .8); m *= np.where((q > k) & (q < k + r.uniform(.12, .3)), .55, 1)      # un tube mort
    return a * m[..., None]
def bandeaux():
    A = Image.new("RGB", (4096, 4096)); w, h = 1024, 160
    for k in range(100):
        nm, ro, ty, f, (fo_, tx, ac) = tirage(k); im = Image.new("RGB", (w, h), fo_); d = ImageDraw.Draw(im); q = k % 5; x = 30
        if q == 0: d.rectangle((0, 0, 150, h), fill=ac); ligne(d, f"{2 + k % 8}F", SA, 18, 30, 132, 130, fo_ if ac != fo_ else tx); x = 176
        elif q in (1, 3): logo(d, 92, 80, 54, ac if ac != fo_ else tx, fo_, k // 3); x = 176
        elif q == 4: d.rectangle((0, h - 22, w, h), fill=ac if ac != fo_ else tx)
        if q == 2: ligne(d, ty, f, x, 22, w * .46, h - 22, tx, .01, tx); ligne(d, nm, f, w * .5, 14, w - 30, h - 14, ac if ac not in (fo_,) else tx, .01, ac)
        elif q == 3: ligne(d, ty + " " + nm, f, x, 14, w - 24, h * .70, tx, .008, tx); ligne(d, ro, SA, x, h * .72, w - 200, h - 12, tx)
        else:
            s = next((v for a, v in SOUS.items() if ty.startswith(a)), None); ligne(d, nm if k % 3 else ty + nm, f, x, 12, w * .66, h - (30 if q == 4 else 12), tx, .012, tx); ligne(d, ty, SA, w * .69, 20, w - 24, h * .60, tx if ac == fo_ else ac); ligne(d, R.choice(s) if s else ro, SA, w * .69, h * .62, w - 24, h - (30 if q == 4 else 18), tx)
        a = usure(np.asarray(im).astype(np.float32), R, 14, True); A.paste(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)), (k % 4 * w, k // 4 * 163))
    A.save(OUT + "atlas_h.png")
def verticaux():
    A = Image.new("RGB", (4096, 4096)); w, h = 160, 1020
    for k in range(100):
        nm, ro, ty, f, (fo_, tx, ac) = tirage(k * 3 + 11); im = Image.new("RGB", (w, h), fo_); d = ImageDraw.Draw(im); t = ty + nm if len(ty) + len(nm) <= 7 and k % 3 else nm if k % 2 else ty; y0, y1 = 20, h - 20; q = k % 4; cc = ac if ac != fo_ else tx
        if q == 0: d.rectangle((0, 0, w, 130), fill=cc); ligne(d, f"{2 + k % 8}F", SA, 14, 22, w - 14, 110, fo_); y0 = 146
        elif q == 1: logo(d, w / 2, 92, 56, cc, fo_, k // 4); y0 = 170
        elif q == 2: d.rectangle((0, h - 120, w, h), fill=cc); ligne(d, R.choice(("営業中", "24時間", "年中無休")), SA, 10, h - 100, w - 10, h - 20, fo_); y1 = h - 136
        else: d.rectangle((5, 5, w - 6, h - 6), outline=cc, width=7)
        colonne(d, t, f, 14, y0, w - 14, y1, tx, .012, tx); a = usure(np.asarray(im).astype(np.float32), R, 2, True); A.paste(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)), (k % 25 * 163, k // 25 * 1024))
    A.save(OUT + "atlas_v.png")
def panneaux():
    A = Image.new("RGB", (4096, 4096)); w, h = 508, 405; V = RACINE + "ville/"; ph = [V + p for p in ("pub1.jpg", "pub2.jpg", "ens/affiche0.png", "ens/affiche1.png", "ens/affiche2.png", "ens/affiche3.png")]
    for k in range(80):
        nm, ro, ty, f, (fo_, tx, ac) = tirage(k * 5 + 3); im = Image.new("RGB", (w, h), fo_); d = ImageDraw.Draw(im); cc = ac if ac != fo_ else tx; q = k % 8
        if q == 0: p = Image.open(ph[k // 8 % 6]).convert("RGB"); e = max(w / p.width, h / p.height); p = p.resize((int(p.width * e) + 1, int(p.height * e) + 1), Image.LANCZOS); im.paste(p, ((w - p.width) // 2, (h - p.height) // 2)); d.rectangle((0, h - 92, w, h), fill=fo_); ligne(d, nm + ty, f, 16, h - 84, w - 16, h - 10, tx)
        elif q in (1, 5): ligne(d, nm, f, 20, 40, w - 20, h * .60, tx, .02, tx); d.rectangle((0, int(h * .66), w, h), fill=cc); ligne(d, ty, SA, 20, h * .70, w - 20, h * .95, fo_)
        elif q == 2: [d.polygon([(w / 2, h * .45)] + [(w / 2 + 900 * math.cos(a + b), h * .45 + 900 * math.sin(a + b)) for b in (0, math.pi / 24)], fill=tuple(int(c * .82 + 20) for c in fo_)) for a in [i * math.pi / 12 for i in range(24)]]; ligne(d, ty, f, 24, 30, w - 24, h * .55, tx, .03, cc); ligne(d, nm, f, 40, h * .58, w - 40, h - 26, tx, .02, tx)
        elif q == 3: logo(d, w * .24, h * .42, 84, cc, fo_, k // 5); colonne(d, nm, f, w * .52, 20, w * .92, h - 20, tx, .015, tx); ligne(d, ty, SA, 16, h * .76, w * .48, h * .93, tx)
        elif q == 4: ligne(d, ro, SA, 20, h * .30, w - 20, h * .62, tx); ligne(d, ty + " " + nm, SA, 60, h * .68, w - 60, h * .84, cc)
        elif q == 6: d.rectangle((0, 0, w, h * .3), fill=cc); ligne(d, ty, SA, 20, 16, w - 20, h * .27, fo_); ligne(d, nm, f, 24, h * .34, w - 24, h * .78, tx, .02, tx); ligne(d, R.choice(("1F〜8F", "この先 100m", "本日オープン", "お一人様歓迎")), SA, 60, h * .82, w - 60, h * .95, tx)
        else: d.ellipse((w * .5 - 170, 14, w * .5 + 170, 354), fill=cc); ligne(d, ty[:2], f, w * .5 - 140, 80, w * .5 + 140, 290, fo_, .03, fo_); ligne(d, nm, SA, 30, h - 52, w - 30, h - 8, tx)
        a = usure(np.asarray(im).astype(np.float32), R, 5, False); A.paste(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)), (k % 8 * 512, k // 8 * 409))
    A.save(OUT + "atlas_p.png")
if __name__ == "__main__": [globals()[n]() for n in (sys.argv[1:] or ("bandeaux", "verticaux", "panneaux"))]
