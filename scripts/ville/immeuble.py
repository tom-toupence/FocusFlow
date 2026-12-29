# Immeubles commerciaux de Tokyo, modeles en vrai relief : fenetres en retrait, meneaux, balcons, escaliers, enseignes, toits equipes
from matieres import *; from maille import *; import random, json
UVH = lambda k: (k % 4 / 4 + .001, 1 - (k // 4 * 163 + 159) / 4096, k % 4 / 4 + .249, 1 - (k // 4 * 163 + 1) / 4096)
UVV = lambda k: (k % 25 * 163 / 4096, 1 - (k // 25 * 1024 + 1019) / 4096, (k % 25 * 163 + 160) / 4096, 1 - (k // 25 * 1024 + 1) / 4096)
UVP = lambda k: (k % 8 / 8, 1 - (k // 8 * 409 + 404) / 4096, (k % 8 * 512 + 508) / 4096, 1 - (k // 8 * 409 + 1) / 4096)
def uv4(a, x0=0, x1=1): u0, v0, u1, v1 = a; f = lambda x: u0 + (u1 - u0) * x; return ((f(x0), v0), (f(x1), v0), (f(x1), v1), (f(x0), v1))
LED = {"blanc": (1, .97, .9), "froid": (.75, .9, 1), "vert": (.15, 1, .35), "jaune": (1, .8, .12), "rouge": (1, .06, .05), "rose": (1, .12, .5), "bleu": (.08, .3, 1), "cyan": (.1, .85, 1), "orange": (1, .42, .06)}
MUR, MUR2, ALU, SOM, VB, VC, DAL, TOI, VL, VR = range(10)
BLANCS_H = {0, 4, 8, 11, 14, 17, 28, 41, 44, 52, 63, 65, 71, 85, 87, 93, 97}
class Im:
    def __init__(s, nom, L, P, et, H=3.5, rdc=4.4, g=0, mur="carreau_blanc", mur2="sombre"): s.nom, s.L, s.P, s.et, s.H, s.rdc = nom, L, P, et, H, rdc; s.r = random.Random(g + 100); s.b, s.e, s.an = Maille(), Maille(), []; s.mur, s.mur2 = mur, mur2; s.haut = rdc + et * H; s.c = cotes(L, P); s.nh = g * 13
    # ------------------------------------------------ elements
    def vit(s, F, u0, u1, z0, z1, m, r=.16, pas=1.4, tr=.76, cadre=SOM, ep=.05, bord=True):
        """baie vitree en retrait, dormant, meneaux, traverse"""
        b = s.b; b.pan(F, u0, u1, z0, z1, -r, m)
        if bord:
            for q in ((F(u0, 0, z0), F(u1, 0, z0), F(u1, -r, z0), F(u0, -r, z0)), (F(u0, -r, z1), F(u1, -r, z1), F(u1, 0, z1), F(u0, 0, z1)), (F(u0, -r, z0), F(u0, -r, z1), F(u0, 0, z1), F(u0, 0, z0)), (F(u1, 0, z0), F(u1, 0, z1), F(u1, -r, z1), F(u1, -r, z0))): b.q(*q, cadre)
        n = max(1, round((u1 - u0) / pas)); q = -r + .07
        for i in range(n + 1): x = u0 + (u1 - u0) * i / n; b.boite(F, max(u0, x - ep / 2), min(u1, x + ep / 2), -r, q, z0, z1, cadre, "agd")
        for z in [z0 + ep / 2, z1 - ep / 2] + ([z0 + (z1 - z0) * tr] if tr else []): b.boite(F, u0, u1, -r, q - .01, z - ep / 2, z + ep / 2, cadre, "ahb")
    def ens_h(s, F, u0, u1, z0, z1, n0, n1, k=None, f=1., pos=.5):
        """bandeau lumineux, la couleur du fond prolonge l'enseigne"""
        e = s.e; k = s.suiv() if k is None else k; h = z1 - z0; W = u1 - u0; w = min(W, h * 6.4); a = u0 + (W - w) * pos; U = UVH(k); e.boite(F, u0, u1, n0, n1, z0, z1, 3, "hbgd"); e.pan(F, a, a + w, z0, z1, n1, 0, uv4(U), k=f)
        for x0, x1, t in ((u0, a, .985), (a + w, u1, .985)):
            if x1 - x0 > .03: e.pan(F, x0, x1, z0, z1, n1, 0, uv4(U, t, t + .006), k=f)
    def suiv(s):
        s.nh += 7
        while s.nh % 100 in BLANCS_H and s.r.random() < .72: s.nh += 7
        return s.nh % 100
    def ens_v(s, F, u, z0, z1, n0, n1, ep=.32, k=None, f=1., type_="v"):
        """enseigne en drapeau, deux faces"""
        e = s.e; k = s.suiv() if k is None else k; U = uv4(UVV(k) if type_ == "v" else UVP(k % 80)); m = 1 if type_ == "v" else 2; e.boite(F, u, u + ep, n0, n1, z0, z1, 3, "ahb"); e.boite(F, u, u + ep, n0, n1, z0, z1, m, "gd", uv=U, k=f)
        for z in (z0 + .3, z1 - .3): s.b.boite(F, u + ep / 2 - .04, u + ep / 2 + .04, 0, n0, z - .04, z + .04, SOM, "hbgd")
    def panneau(s, F, u0, u1, z0, z1, n0, n1, k, f=1., lampes=0): s.e.boite(F, u0, u1, n0, n1, z0, z1, 3, "hbgd"); s.e.pan(F, u0 + .08, u1 - .08, z0 + .08, z1 - .08, n1, 2, uv4(UVP(k % 80)), k=f)
    def led(s, F, u0, u1, z, n, c, f=1., h=.07): s.e.boite(F, u0, u1, n, n + .06, z, z + h, 4, "ahb", col=LED[c], k=f)
    def clim(s, F, u, z, n=.05):
        """groupe exterieur accroche au mur"""
        b = s.b; b.boite(F, u, u + .82, n, n + .32, z, z + .62, ALU); a = [F(u + .30 + .24 * math.cos(t * math.pi / 4), n + .325, z + .31 + .24 * math.sin(t * math.pi / 4)) for t in range(8)]; [b.q(a[0], a[i], a[i + 1], a[min(i + 2, 7)], SOM) for i in (1, 3, 5)]; b.boite(F, u - .02, u + .84, 0, n + .3, z - .06, z, SOM, "ahb")
    def lampe(s, F, u, n, z, W, col=(1, .93, .82), t=(3, .8)): x, y, _ = F(u, n, 0); s.an.append(["lampe", round(x, 2), round(y, 2), z, W, list(col), list(t), round(math.degrees(math.atan2(F.n[1], F.n[0])), 1)])
    # ------------------------------------------------ facades
    def rdcv(s, F, W, f=1.3, ens=True, n=1):
        """rez-de-chaussee commercant : vitrines, bandeaux, auvent, lumiere sur le trottoir"""
        r, z1 = s.r, s.rdc - 1.35; w = W / n; T = []
        for i in range(n): a, c = i * w + .25, (i + 1) * w - .25; T.append((a, c, .12, z1)); s.vit(F, a, c, .12, z1, VR, .45, r.choice((1.1, 1.8, 2.4)), .8, r.choice((ALU, SOM)))
        s.b.mur(F, 0, W, 0, s.rdc, T, MUR2)
        for i in range(n):
            a, c = i * w + .15, (i + 1) * w - .15
            if ens: s.ens_h(F, a, c, z1 + .08, s.rdc - .12, 0, .42, f=f * r.uniform(.8, 1.5), pos=r.random())
            if r.random() < .5: s.b.boite(F, a, c, 0, r.uniform(.9, 1.5), z1 - .08, z1 + .04, r.choice((ALU, SOM)), "ahbgd")
            if r.random() < .6: s.led(F, a, c, z1 + .01, .43, r.choice(("blanc", "froid", "jaune")), 1.2)
            for q in range(max(1, round((c - a) / 7))): s.lampe(F, a + (c - a) * (q + .5) / max(1, round((c - a) / 7)), 1.1, z1 - .15, 150 * f, r.choice(((1, .95, .86), (1, .86, .66), (.86, .94, 1))), (min(5, c - a), 1.2))
    def commerce(s, F, W, k0=0, cage=None, vert=None, f=1., led=.35, dens=1.):
        """un commerce par etage : baie pleine largeur et bandeau d'enseigne"""
        r, H = s.r, s.H; cage = r.choice((0, 2.6, 3.2)) if cage is None and W > 8 else (cage or 0); g = r.random() < .5; u0, u1 = (cage + .3, W - .35) if g else (.35, W - cage - .3); T = []
        for k in range(k0, s.et):
            z = s.rdc + k * H; h = r.uniform(.85, 1.25); T.append((u0, u1, z + h - .4, z + H - .45)); s.vit(F, u0, u1, z + h - .4, z + H - .45, VC, .2, r.choice((1.2, 1.5, 2.2)), r.choice((0, .78)), r.choice((SOM, ALU)))
            if r.random() < dens:
                n = 1 if u1 - u0 < 15 else r.choice((1, 2)); q = (u1 - u0) / n
                for i in range(n): s.ens_h(F, u0 + i * q + .04, u0 + (i + 1) * q - .04, z - .42, z - .42 + h, 0, .3, f=f * r.choice((.55, .8, 1, 1, 1.35)), pos=r.choice((.1, .5, .5, .9)))
            if r.random() < led: c = r.choice(list(LED)); s.led(F, u0, u1, z - .5, .3, c, 1.3); r.random() < .5 and s.led(F, u0, u1, z - .42 + h, .3, c, 1.3)
            if r.random() < .30: a = r.uniform(u0, max(u0, u1 - 3.4)); s.e.pan(F, a, min(u1, a + r.uniform(1.6, 3.2)), z + h - .3, z + H - .55, -.13, 2, uv4(UVP(r.randrange(80))), k=.16)      # affiche collee dans la vitre
        s.b.mur(F, 0, W, s.rdc + k0 * H, s.haut, T, MUR)
        if cage:                # cage d'escalier : jour vertical, paliers eclaires, grande enseigne
            c = cage / 2 if g else W - cage / 2
            if r.random() < .75 or vert: s.tour_v(F, c - .75, c + .75, s.rdc + .4, s.haut - .6, .06, .34, f)
    def tour_v(s, F, u0, u1, z0, z1, n0, n1, f=1.):
        """grande enseigne verticale a plat, decoupee en modules"""
        h = (u1 - u0) * 6.4; n = max(1, round((z1 - z0) / h)); h = (z1 - z0) / n
        for i in range(n): s.e.boite(F, u0, u1, n0, n1, z0 + i * h + .04, z0 + (i + 1) * h - .04, 3, "hbgd"); s.e.pan(F, u0 + .05, u1 - .05, z0 + i * h + .09, z0 + (i + 1) * h - .09, n1, 1, uv4(UVV(s.suiv())), k=f)
    def drapeaux(s, F, u, z0, z1, larg=1.15, f=1., mode="pile"):
        """enseignes en drapeau : une par etage ou une grande"""
        if mode == "pile":
            z = z0
            while z < z1 - .9: h = larg * s.r.choice((.8, .8, .8, 1.6)); h = min(h, z1 - z); s.ens_v(F, u, z, z + h - .08, .14, .14 + larg, .28, f=f * s.r.uniform(.6, 1.3), type_="p" if h < larg * 1.2 else "p"); z += h
        else: s.ens_v(F, u, z0, z1, .2, .2 + (z1 - z0) / 6.4, .4, f=f)
    def bureau(s, F, W, k0=0, all_=.92, fin_=True, m=VB, ens=.12):
        """bandes vitrees horizontales, allege pleine, brise-soleil"""
        T = []
        for k in range(k0, s.et): z = s.rdc + k * s.H; T.append((.45, W - .45, z + all_, z + s.H - .62)); s.vit(F, .45, W - .45, z + all_, z + s.H - .62, m, .18, 1.35, 0 if s.H < 3.4 else .74, ALU if k % 1 == 0 else SOM); fin_ and s.b.boite(F, .3, W - .3, 0, .22, z + s.H - .60, z + s.H - .54, ALU, "ahb"); s.b.boite(F, 0, W, 0, .05, z + .02, z + .10, MUR2, "ahb"); s.r.random() < ens and s.ens_h(F, W * .12, W * .88, z - .3, z + .75, .03, .22, f=.8)
        s.b.mur(F, 0, W, s.rdc + k0 * s.H, s.haut, T, MUR)
    def trame(s, F, W, k0=0, mod=2.7, l=1.65, h=1.7, all_=.85, m=VB, clim=0., rideau=0):
        """fenetres percees, appuis saillants"""
        n = max(1, int((W - .6) / mod)); d = (W - n * mod) / 2; T = []
        for k in range(k0, s.et):
            z = s.rdc + k * s.H
            for i in range(n):
                a = d + i * mod + (mod - l) / 2; T.append((a, a + l, z + all_, z + all_ + h)); s.vit(F, a, a + l, z + all_, z + all_ + h, m, .17, l / 2, 0, ALU); s.b.boite(F, a - .06, a + l + .06, 0, .09, z + all_ - .07, z + all_, DAL, "ahbgd")
                if s.r.random() < clim: s.clim(F, a + l * .2, z + .08)
        s.b.mur(F, 0, W, s.rdc + k0 * s.H, s.haut, T, MUR)
    def rideau(s, F, W, k0=0, pas=1.5, m=VB, ail=.16):
        """mur-rideau : raidisseurs verticaux, allege opaque"""
        z0 = s.rdc + k0 * s.H; s.b.pan(F, 0, W, z0, s.haut, -.06, m); n = max(1, round(W / pas))
        for i in range(n + 1): x = W * i / n; s.b.boite(F, max(0, x - .03), min(W, x + .03), -.06, ail, z0, s.haut, ALU, "agd")
        for k in range(k0, s.et): z = s.rdc + k * s.H; s.b.boite(F, 0, W, -.06, .03, z - .35, z + .55, MUR2, "ahb")
    def logement(s, F, W, k0=0, prof=1.3, garde="plein", m=VL):
        """balcons filants : dalle, garde-corps, separations, portes-fenetres, climatiseurs"""
        T = []; mod = 5.6; n = max(1, round(W / mod)); w = W / n; b = s.b
        for k in range(k0, s.et):
            z = s.rdc + k * s.H; b.boite(F, .1, W - .1, 0, prof, z - .18, z, DAL, "ahbgd")
            for i in range(n): a = i * w; T += [(a + .7, a + w * .52, z + .05, z + 2.15), (a + w * .62, a + w - .7, z + .05, z + 2.15)]; [s.vit(F, *t, m, .12, 1.0, 0, ALU) for t in T[-2:]]; b.boite(F, a - .04, a + .04, 0, prof - .05, z, z + 2.0, DAL, "agdh"); s.r.random() < .8 and s.clim(F, a + w * .54, z + .06, .1)
            if garde == "plein": b.boite(F, .1, W - .1, prof - .1, prof, z, z + 1.12, MUR2 if k % 1 else MUR, "arhgd")
            elif garde == "verre": b.boite(F, .1, W - .1, prof - .04, prof, z + .1, z + 1.05, ALU, "ar"); b.boite(F, .1, W - .1, prof - .07, prof + .03, z + 1.05, z + 1.12, SOM, "ahbr")
            else:
                [b.boite(F, .1 + q * .16, .125 + q * .16, prof - .06, prof - .03, z, z + 1.1, SOM, "agd") for q in range(int((W - .2) / .16))]; b.boite(F, .1, W - .1, prof - .08, prof, z + 1.08, z + 1.14, SOM, "ahbr")
            b.boite(F, .1, .2, 0, prof, z, z + 1.12, MUR, "gdh"); b.boite(F, W - .2, W - .1, 0, prof, z, z + 1.12, MUR, "gdh")
        b.mur(F, 0, W, s.rdc + k0 * s.H, s.haut, T, MUR)
    def pignon(s, F, W, k0=0, dens=.35, pub=None):
        """mur aveugle : petites fenetres, descentes, gaines, climatiseurs, panneau"""
        r, b = s.r, s.b; T = []; X_ = [x for x in (W * .22, W * .5, W * .78) if W > 5] or [W / 2]
        for k in range(k0, s.et):
            z = s.rdc + k * s.H
            for x in X_:
                if r.random() < dens: l = r.choice((.7, .9, 1.5)); T.append((x - l / 2, x + l / 2, z + 1.1, z + 2.2)); s.vit(F, *T[-1], VB, .14, l, 0, ALU)
                elif r.random() < .30: s.clim(F, x - .4, z + .5, .08)
            b.boite(F, 0, W, 0, .04, z - .02, z + .05, MUR2, "ahb")
        b.mur(F, 0, W, s.rdc + k0 * s.H, s.haut, T, MUR); z0 = s.rdc * (k0 == 0) + k0 * s.H
        for x in (r.uniform(.3, .8), W - r.uniform(.3, .8)): b.boite(F, x, x + .12, 0, .13, 0, s.haut, ALU, "agd")
        if r.random() < .5 and W > 6: x = r.uniform(W * .3, W * .6); q = r.uniform(.45, .8); b.boite(F, x, x + q, .05, .05 + q, s.rdc, s.haut + .9, ALU, "agdh")
        if pub: h = min(s.et * s.H * .6, (W - 1) / 1.25); w = h * 1.25; z = s.haut - h - 1.2; s.panneau(F, (W - w) / 2, (W + w) / 2, z, z + h, 0, .35, pub, .9)
    def escalier(s, F, u0, u1, n0=.1, prof=1.5, k0=0, c=ALU):
        """escalier de secours metallique : paliers, volees croisees, garde-corps, tubes lumineux"""
        b, H = s.b, s.H; q = 1.3
        for k in range(k0, s.et + 1):
            z = s.rdc + (k - 1) * H if k else 0; zz = s.rdc + k * H; g = k % 2; b.boite(F, u0, u1, n0, n0 + prof, zz - .10, zz, c, "ahbgd") if k else None; h = zz - z
            a0, a1 = (u0 + q, u1 - q) if g else (u1 - q, u0 + q)
            for n in (n0 + .08, n0 + prof - .12): A, B = F(a0, n, z), F(a1, n, zz); b.tige(A, B, .09, c); b.tige((A[0], A[1], A[2] + 1), (B[0], B[1], B[2] + 1), .025, c)
            m = max(3, round(h / .24))
            for i in range(m): x = a0 + (a1 - a0) * (i + .5) / m; zi = z + h * (i + .5) / m; b.boite(F, x - .14, x + .14, n0 + .1, n0 + prof - .1, zi - .02, zi + .02, c, "ahb"); i % 2 or b.boite(F, x - .015, x + .015, n0 + prof - .1, n0 + prof - .07, zi, zi + 1, c, "agd")
            if k:
                for x in np.arange(u0, u1, .2): b.boite(F, x, x + .025, n0 + prof - .05, n0 + prof - .02, zz, zz + 1.05, c, "agd")
                b.boite(F, u0, u1, n0 + prof - .07, n0 + prof, zz + 1.02, zz + 1.08, c, "ahbr"); s.e.boite(F, (u0 + u1) / 2 - .5, (u0 + u1) / 2 + .5, n0 + .05, n0 + .16, zz + H - .4, zz + H - .32, 4, "ahb", col=(.86, .95, 1), k=1.6) if k < s.et else None
        for x in (u0, u1): [b.boite(F, x - .06, x + .06, n - .06, n + .06, 0, s.haut + 1.1, c, "arhgd") for n in (n0 + .02, n0 + prof)]
    # ------------------------------------------------ toit
    def toit(s, riche=1., pub=None, garde=True):
        """acrotere, edicule d'ascenseur, reservoir, armoires, gaines, groupes froids (modeles places dans la scene)"""
        b, r, L, P, z = s.b, s.r, s.L, s.P, s.haut; h = r.uniform(.6, 1.15); I = Fr(0, 0, 1, 0); b.q((0, 0, z), (L, 0, z), (L, P, z), (0, P, z), TOI)
        for F, W in s.c.values(): b.boite(F, 0, W, -.22, 0, z, z + h, MUR, "arh"); b.boite(F, -.04, W + .04, -.27, .05, z + h, z + h + .06, ALU, "arhb")
        l, p = min(r.uniform(3, 4.6), L * .5), min(r.uniform(3.2, 5.5), P * .45); x0 = r.choice((.6, L - l - .6, (L - l) / 2)); y0 = P - p - r.uniform(.6, 1.5); he = r.uniform(2.6, 3.4); F = Fr(x0, y0, 1, 0); b.boite(F, 0, l, -p, 0, z, z + he, MUR, "arhgd"); b.boite(F, -.12, l + .12, -p - .12, .12, z + he, z + he + .14, DAL, "arhbgd"); b.boite(F, .5, 1.4, 0, .04, z + .1, z + 2.1, SOM, "ahgd"); s.e.boite(F, .6, 1.3, .02, .16, z + 2.25, z + 2.34, 4, "ahb", col=(1, .93, .8), k=1.8); s.lampe(F, .95, .5, z + 2.3, 26, (1, .9, .74), (.6, .3))
        occ = [(x0 - .3, y0 - .3, x0 + l + .3, P)]
        def place(w, d, essais=14):
            for _ in range(essais):
                x, y = r.uniform(.7, max(.8, L - w - .7)), r.uniform(.7, max(.8, P - d - .7))
                if x + w < L - .4 and y + d < P - .4 and not any(x < o[2] and x + w > o[0] and y < o[3] and y + d > o[1] for o in occ): occ.append((x - .35, y - .35, x + w + .35, y + d + .35)); return x, y
        q = r.random(); zt = z + he + .14
        if q < .55: a = min(2.0, l - .8); c = min(3.0, p - .8); s.reservoir(x0 + l / 2 - a / 2, y0 + p / 2 - c / 2, a, c, zt + .5, r.uniform(1.5, 2.2), zt)
        else: ha = r.uniform(3, 7); b.tige((x0 + l / 2, y0 + p / 2, zt), (x0 + l / 2, y0 + p / 2, zt + ha), .05, ALU); [b.tige((x0 + l / 2 - .7, y0 + p / 2, zt + ha * t), (x0 + l / 2 + .7, y0 + p / 2, zt + ha * t), .02, ALU) for t in (.7, .8, .9)]
        A = L * P * riche
        if A > 90 and (c := place(4.2, 1.7)): G_ = Fr(*c, 1, 0); b.boite(G_, 0, 4, -1.6, 0, z + .15, z + 2.4, ALU, "arhgd"); [b.boite(G_, .03 + i, .97 + i, 0, .03, z + .3, z + 2.3, ALU, "ahbgd") for i in range(4)]
        for _ in range(int(A / 55) + 1):
            m, w, d = r.choice((("clim2", 2.1, 1.3), ("clim2", 2.1, 1.3), ("clim2", 2.1, 1.3), ("hvac", 2.8, 1.6), ("cta", 3.6, 1.9), ("cta_b", 3.6, 1.8), ("gaine", 5., 3.9), ("tourelle", 1.6, 1.5), ("ventil", 5., 2.6)))
            for j in range(r.choice((1, 1, 2, 3))):
                if c := place(w, d): s.an.append(["prop", m, round(c[0] + w / 2, 2), round(c[1] + d / 2, 2), round(z + .02, 2), r.choice((0, 90, 180, 270)) if abs(w - d) < .5 else r.choice((0, 180))])
        for _ in range(int(A / 80) + 1):       # gaines et tuyaux
            t = r.choice((.12, .2, .45)); x, y = r.uniform(1, L - 1), r.uniform(1, P - 1); G_ = Fr(0, 0, 1, 0)
            if r.random() < .5: x2 = r.uniform(1, L - 1); b.boite(G_, min(x, x2), max(x, x2), -y - t, -y, z + .25, z + .25 + t, ALU, "arhgd")
            else: y2 = r.uniform(1, P - 1); b.boite(G_, x, x + t, -max(y, y2), -min(y, y2), z + .25, z + .25 + t, ALU, "arhgd")
        if garde and h < .9:
            for F, W in s.c.values(): [b.boite(F, 0, W, -.14, -.11, z + h + a, z + h + a + .035, ALU, "arhb") for a in (.3, .55)]; [b.boite(F, x, x + .035, -.14, -.11, z + h, z + h + .58, ALU, "argd") for x in np.arange(0, W, 1.6)]
        if pub: s.pub_toit(*pub)
    def reservoir(s, x, y, l, p, z, h, zs):
        """citerne en panneaux nervures sur chaises metalliques"""
        b = s.b; F = Fr(x, y, 1, 0); b.boite(F, 0, l, -p, 0, z, z + h, ALU, "arhgd")
        for G_, W in ((F, l), (Fr(x + l, y, 0, 1), p), (Fr(x + l, y + p, -1, 0), l), (Fr(x, y + p, 0, -1), p)):
            n, m = max(1, round(W / .9)), max(1, round(h / .9)); [b.boite(G_, W * i / n - .025, W * i / n + .025, 0, .05, z, z + h, ALU, "agd") for i in range(n + 1)]; [b.boite(G_, 0, W, 0, .05, z + h * i / m - .025, z + h * i / m + .025, ALU, "ahb") for i in range(m + 1)]
        for a, c in ((.1, .1), (l - .1, .1), (.1, p - .1), (l - .1, p - .1)): b.boite(F, a - .06, a + .06, -c - .06, -c + .06, zs, z, SOM, "argd")
    def pub_toit(s, cote, h, k=0, f=1., base=1.6):
        """panneau publicitaire de toit sur charpente, face a un cote"""
        F, W = s.c[cote]; b = s.b; z = s.haut + base; u0, u1 = .3, W - .3; w = min(u1 - u0, h * 1.9); u0 = (W - w) / 2; u1 = u0 + w; n = max(2, round(w / 2)); s.e.boite(F, u0, u1, -.9, -.55, z, z + h, 3, "hbgdr"); s.e.pan(F, u0 + .1, u1 - .1, z + .1, z + h - .1, -.54, 2, uv4(UVP(k % 80)), k=f)
        for i in range(n + 1): x = u0 + w * i / n; b.tige(F(x, -1, s.haut), F(x, -1, z + h), .06, SOM); b.tige(F(x, -3.2, s.haut), F(x, -1, z + h * .8), .05, SOM); b.tige(F(x, -3.2, s.haut), F(x, -1, z), .04, SOM)
        for a in (0, .5, 1): b.tige(F(u0, -1.05, z + h * a), F(u1, -1.05, z + h * a), .05, SOM)
        for i in range(max(2, round(w / 2.5))): x = u0 + w * (i + .5) / max(2, round(w / 2.5)); b.tige(F(x, -.55, z + h), F(x, .5, z + h + .35), .025, SOM)
    # ------------------------------------------------ objet final
    def fini(s, vc=dict(), vb=dict(), vl=dict(), vr=dict(), toit_c=(.13, .15, .14)):
        e = lambda k, **d: vitre(f"V_{k}_{s.nom}", Etage=s.H, Base=s.rdc % s.H if k != "r" else 0, Graine=float(hash_(s.nom) % 97), **d); H = s.H
        mats = [mat_mur(s.mur), mat_mur(s.mur2), uni("B_alu", (.42, .43, .44), .42, .5, .3), uni("B_sombre", (.035, .036, .04), .4, .5, .2), e("b", **{**dict(Largeur=4.2, Allume=.55, Chaud=.18, Force=1.1, Profondeur=7), **vb}), e("c", **{**dict(Largeur=5, Allume=.80, Chaud=.35 + .55 * ((hash_(s.nom) % 7) / 6), Force=1.05, Boutique=.45, Profondeur=7), **vc}), uni("B_dalle", (.30, .30, .29), .6, 0, .2), etanch("T_" + s.nom, toit_c), e("l", **{**dict(Largeur=2.8, Allume=.45, Chaud=.8, Force=.9, Profondeur=5), **vl}), vitre(f"V_r_{s.nom}", Etage=s.rdc, Base=0, **{**dict(Largeur=4.4, Allume=1., Chaud=.45, Force=2.2, Boutique=.8, Profondeur=8, Graine=float(hash_(s.nom) % 89)), **vr})]
        o = s.b.objet(s.nom, mats); o["annexes"] = json.dumps(s.an); R = [o]
        if s.e.f: R.append(s.e.objet(s.nom + "_e", [enseigne("E_h", "atlas_h.png"), enseigne("E_v", "atlas_v.png"), enseigne("E_p", "atlas_p.png", 5.5), uni("B_caisson", (.05, .05, .055), .4, .5, .2), diode()]))
        return R
def hash_(t): h = 7; [h := (h * 31 + ord(c)) % 1000003 for c in t]; return h
def etanch(nom, c):
    """membrane de toit mouillee, flaques"""
    if nom in bpy.data.materials: return bpy.data.materials[nom]
    m, t, g = neuf(nom); tc = g.n('TexCoord'); n = g.n('TexNoise'); n.inputs['Scale'].default_value = .35; n.inputs['Detail'].default_value = 5; t.links.new(tc.outputs['Object'], n.inputs['Vector']); n2 = g.n('TexNoise'); n2.inputs['Scale'].default_value = 1.7; n2.inputs['Detail'].default_value = 6; t.links.new(tc.outputs['Object'], n2.inputs['Vector']); f = g.liss(X(g, n.outputs[0]), .48, .58); b = g.n('BsdfPrincipled'); t.links.new(g.mix(1., (*c, 1), g.gris(g.liss(X(g, n2.outputs[0]), .3, .7, .6, 1.25)), 'MULTIPLY'), b.inputs['Base Color']); g.lie(b.inputs['Roughness'], .55 - .47 * f); b.inputs['Specular IOR Level'].default_value = .5; return fin(m, t, g, b)
