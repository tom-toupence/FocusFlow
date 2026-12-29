# Immeubles commerciaux de la ville : python prep_com.py sortie.blend groupe (heros, rue, fond1, fond2)
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from immeuble import *
out, grp = sys.argv[1:3]; bpy.ops.wm.read_factory_settings(use_empty=True); G_ = []; r = random.Random(4)
def socle(a, *cs):       # murs du rez-de-chaussee des cotes sans vitrine
    for c in cs: a.b.mur(a.c[c][0], 0, a.c[c][1], 0, a.rdc, [], MUR)
def ecran(a, F, u0, u1, z0, z1, n0, n1, img, f=9., nom="ecran"):
    """ecran a diodes : objet a part, cadre et mat"""
    e = Maille(); e.boite(F, u0, u1, n0, n1, z0, z1, 1, "hbgdr"); e.pan(F, u0 + .15, u1 - .15, z0 + .15, z1 - .15, n1, 0); m, t, g = neuf(f"L_{nom}"); i = g.n('TexImage', image=charge_img(img), extension='EXTEND'); b = g.n('BsdfPrincipled'); b.inputs['Base Color'].default_value = (.008, .008, .01, 1); b.inputs['Roughness'].default_value = .3; hs = g.n('HueSaturation'); hs.inputs['Saturation'].default_value = 1.25; t.links.new(i.outputs[0], hs.inputs['Color']); t.links.new(hs.outputs[0], b.inputs['Emission Color']); g.lie(b.inputs['Emission Strength'], vue(g, .27) * f); fin(m, t, g, b); o = e.objet(nom, [m, uni("B_caisson", (.05, .05, .055), .4, .5, .2)]); o["parent"] = a.nom; return o
EN = RACINE + "ville/ens/"
if grp == "heros":
    # --- H1 : angle du grand carrefour, tour d'angle a balcons annulaires, bandeaux a chaque etage, ecran en tete
    a = Im("h1", 26, 22, 8, 3.7, 5.2, 5, "sombre", "tole_blanche"); z8 = a.haut; a.haut += 15.6; F, W = a.c["av"]; Rr = 4.6; a.b.mur(F, Rr, W, 0, a.rdc, [(Rr + .3, W - .4, .1, 3.6)], MUR); a.vit(F, Rr + .3, W - .4, .1, 3.6, VR, .5, 2.2, .8, ALU)
    for i, (u0, u1, f) in enumerate(((Rr + .2, 11.5, 1.5), (11.7, 18.6, 1.7), (18.8, W - .2, 1.3))): a.ens_h(F, u0, u1, 3.7, 5.1, 0, .6, k=(37, 21, 58)[i], f=f)
    for q in range(4): a.lampe(F, Rr + 2.5 + q * 5.4, 1.2, 3.5, 260, (1, .95, .86), (5, 1.2))
    T = []; seq = ("jaune", "vert", "blanc", "rouge", "vert", "cyan", "jaune", "vert", "vert", "rouge"); KH = iter((13, 58, 88, 40, 36, 61, 27, 19, 26, 47, 69, 34, 56, 81, 12, 92, 21, 5, 83, 62, 40, 30, 7)); KG = iter((74, 78, 5, 27, 0, 57, 13, 69, 96, 6))
    for k in range(a.et):
        z = a.rdc + k * a.H; T.append((Rr + .1, W - .3, z + .95, z + a.H - .35)); a.vit(F, *T[-1], VC, .22, 1.5, .8, SOM); h = 1.05; n = 1 + (k % 3 == 1) + (k % 4 == 2); q = (W - Rr - .4) / n
        for i in range(n): a.ens_h(F, Rr + .15 + i * q, Rr + .15 + (i + 1) * q - .05, z - .1, z + h - .1, 0, .34, k=next(KH), f=(.8, 1.1, .7, 1.25, .9)[(k * 2 + i) % 5], pos=(.5, .15, .85)[(k + i) % 3])
        for dz in (-.17, h - .09): a.led(F, Rr + .1, W - .2, z + dz, .33, seq[k], 1.7, .09)
    a.b.mur(F, Rr, W, a.rdc, a.haut, T, MUR)
    G2, W2 = a.c["ga"]; a.b.mur(G2, 0, W2 - Rr, 0, a.rdc, [(.4, W2 - Rr - .3, .1, 3.6)], MUR); a.vit(G2, .4, W2 - Rr - .3, .1, 3.6, VR, .5, 2.2, .8, ALU); a.ens_h(G2, .3, 8.4, 3.7, 5.1, 0, .5, k=64, f=1.4); a.ens_h(G2, 8.6, W2 - Rr - .2, 3.7, 5.1, 0, .5, k=17, f=1.2); a.lampe(G2, 5, 1.2, 3.5, 260); a.lampe(G2, 13, 1.2, 3.5, 260); T = []
    for k in range(a.et): z = a.rdc + k * a.H; T.append((.3, W2 - Rr - .1, z + .95, z + a.H - .35)); a.vit(G2, *T[-1], VC, .22, 1.5, .8, SOM); a.ens_h(G2, .2, W2 - Rr - .1, z - .1, z + .95, 0, .34, k=next(KG), f=(1.1, .7, 1.2, .9)[k % 4], pos=(.2, .8, .5)[k % 3]); a.led(G2, .2, W2 - Rr - .1, z - .17, .33, seq[k], 1.7, .09)
    a.b.mur(G2, 0, W2 - Rr, a.rdc, a.haut, T, MUR)
    n = 14                  # quart de cylindre
    for i in range(n):
        t0, t1 = [math.pi + math.pi / 2 * (i + j) / n for j in (0, 1)]; p0, p1 = [(Rr + Rr * math.cos(t), Rr + Rr * math.sin(t)) for t in (t0, t1)]; w = math.dist(p0, p1); A = Fr(*p0, (p1[0] - p0[0]) / w, (p1[1] - p0[1]) / w); a.b.pan(A, 0, w, 0, a.rdc - 1, -.5, VR); a.b.pan(A, 0, w, a.rdc - 1, a.rdc, .3, MUR2)
        for k in range(a.et): z = a.rdc + k * a.H; a.b.pan(A, 0, w, z + .9, z + a.H - .2, -.7, VC); a.b.boite(A, -.01, w + .01, -.8, .55, z - .12, z + .06, DAL, "ahb"); a.b.boite(A, -.01, w + .01, .48, .55, z + .06, z + 1.02, MUR2, "arh"); a.b.boite(A, -.01, w + .01, -.75, -.65, z + a.H - .25, z + a.H, SOM, "a"); a.led(A, -.01, w + .01, z - .14, .56, ("blanc", "vert", "jaune", "cyan")[k % 4], 1.4, .08); a.b.boite(A, 0, .06, -.7, -.6, z, z + a.H, ALU, "agd")
        a.b.pan(A, -.01, w + .01, z8 - .1, a.haut, 0, MUR); a.b.boite(A, -.01, w + .01, -.2, .75, a.haut, a.haut + .5, SOM, "ahbr")
    # ecran d'angle : cote, quart de cercle, facade ; image continue le long du developpe
    e = Maille(); n1, zb, zh = .62, z8 + .5, a.haut - .3; ra = Rr + n1; uc = 3.2; P_ = [G2(uc, n1, 0)[:2], G2(W2 - Rr, n1, 0)[:2]] + [(Rr + ra * math.cos(math.pi + math.pi / 2 * i / 20), Rr + ra * math.sin(math.pi + math.pi / 2 * i / 20)) for i in range(1, 21)] + [F(W + .1, n1, 0)[:2]]; S_ = [0]
    [S_.append(S_[-1] + math.dist(p, q)) for p, q in zip(P_, P_[1:])]
    for i in range(len(P_) - 1): (x0, y0), (x1, y1) = P_[i], P_[i + 1]; u0, u1 = S_[i] / S_[-1], S_[i + 1] / S_[-1]; e.q((x0, y0, zb), (x1, y1, zb), (x1, y1, zh), (x0, y0, zh), 0, ((u0, 0), (u1, 0), (u1, 1), (u0, 1))); w_ = math.dist(P_[i], P_[i + 1]); B_ = Fr(x0, y0, (x1 - x0) / w_, (y1 - y0) / w_); [e.boite(B_, -.01, w_ + .01, -.55, .06, *t, 1, "ahbr") for t in ((zb - .28, zb), (zh, zh + .28))]
    for i, k in ((0, 0), (len(P_) - 2, 1)): (x0, y0), (x1, y1) = P_[i], P_[i + 1]; w_ = math.dist(P_[i], P_[i + 1]); B_ = Fr(x0, y0, (x1 - x0) / w_, (y1 - y0) / w_); u = w_ if k else 0; e.boite(B_, u - .2 * (1 - k), u + .2 * k + .01, -.62, .06, zb - .28, zh + .28, 1, "aghbd")
    print("ecran d'angle", round(S_[-1], 1), "x", round(zh - zb, 1), "facade a", round(S_[-2] / S_[-1], 2)); o_ = ecran(a, F, 0, 1, 0, 1, 0, 1, EN + "ecran_angle.png", 9, "h1_ecran"); M_ = list(o_.data.materials); bpy.data.objects.remove(o_); o_ = e.objet("h1_ecran", M_); o_["parent"] = "h1"; G_.append(o_)
    a.pignon(*a.c["dr"], dens=.15); a.pignon(*a.c["ar"], dens=.4); socle(a, "dr", "ar"); a.toit(1.2, garde=False); G_ += a.fini(vc=dict(Force=.75, Allume=.34, Chaud=.38, Largeur=3.4), vr=dict(Force=2.6))
    # --- C1 : grand magasin d'electronique, bandeaux rouges et blancs pleine largeur
    a = Im("c1", 24, 20, 8, 3.9, 5.4, 6, "tole_blanche", "sombre"); F, W = a.c["av"]; a.rdcv(F, W, 1.6, n=3); T = []
    for k in range(a.et):
        z = a.rdc + k * a.H; T.append((.5, W - .5, z + 1.3, z + a.H - .5)); a.vit(F, *T[-1], VC, .2, 2.2, .78, ALU)
        if k in (0, 1, 3, 5): a.ens_h(F, .2, W - .2, z - .5, z + 1.15, 0, .5, k={0: 68, 1: 7, 3: 71, 5: 5}[k], f=1.3)
        else: [a.ens_h(F, .2 + i * W / 3, (i + 1) * W / 3 - .1, z - .2, z + 1.05, 0, .3, f=r.choice((.7, 1, 1.2))) for i in range(3)]
    a.b.mur(F, 0, W, a.rdc, a.haut, T, MUR); a.rdcv(*a.c["ga"], 1.2, n=2); a.commerce(*a.c["ga"], cage=3, led=.5); a.drapeaux(F, .1, 6, a.haut - 1, 1.5, 1.1); a.pignon(*a.c["dr"]); a.pignon(*a.c["ar"]); socle(a, "dr", "ar"); a.toit(1.3, pub=("av", 7, 1, 1.1)); G_ += a.fini(vc=dict(Force=1.15, Chaud=.45, Allume=.85))
    # --- C2 et C3
    a = Im("c2", 23, 22, 12, 3.8, 5, 7, "bleu_gris", "sombre"); a.rdcv(*a.c["av"], 1.3, n=3); a.rideau(*a.c["av"]); a.rdcv(*a.c["ga"], n=2); a.bureau(*a.c["ga"]); a.pignon(*a.c["dr"]); a.pignon(*a.c["ar"]); socle(a, "dr", "ar"); a.tour_v(a.c["av"][0], .6, 2.2, 6, 34, .2, .6, .9); a.toit(1.2, pub=("av", 5, 33)); G_ += a.fini()
    a = Im("c3", 34, 20, 8, 3.7, 5, 8, "carreau_beige", "sombre"); a.rdcv(*a.c["av"], 1.4, n=4); a.commerce(*a.c["av"], cage=3.2, led=.4); a.rdcv(*a.c["ga"], n=2); a.commerce(*a.c["ga"]); a.pignon(*a.c["dr"]); a.pignon(*a.c["ar"]); socle(a, "dr", "ar"); a.toit(1.2); G_ += a.fini()
elif grp == "rue":
    # --- cote droit de l'avenue : le pignon "ga" donne sur l'avenue
    a = Im("r2", 22, 11, 2, 3.6, 4.8, 9, "carreau_blanc", "sombre"); F, W = a.c["ga"]; a.rdcv(F, W, 1.6); a.commerce(F, W, cage=2.8, vert=True, led=.6); a.pignon(*a.c["av"], dens=.3); a.escalier(a.c["av"][0], 12, 18.5); a.pignon(*a.c["dr"]); a.pignon(*a.c["ar"]); socle(a, "av", "dr", "ar"); a.drapeaux(F, W - .35, 5.4, a.haut - 1, 1.5, 1.1); a.toit(1.2); G_ += a.fini()
    a = Im("r3", 21, 16, 11, 3.6, 4.8, 10, "tole_blanche", "sombre"); F, W = a.c["ga"]; a.rdcv(F, W, 1.5, n=2); a.commerce(F, W, cage=3.0, led=.7); a.pignon(*a.c["dr"]); a.pignon(*a.c["ar"]); socle(a, "av", "dr", "ar"); A_, WA = a.c["av"]; T = []
    a.b.mur(A_, 0, WA, a.rdc, a.haut, [], MUR); [a.b.boite(A_, 0, WA, 0, .03, z_, z_ + .05, SOM, "ahb") for z_ in np.arange(7.5, a.haut, 2.4)]; [a.b.boite(A_, u_, u_ + .05, 0, .03, a.rdc, a.haut, SOM, "agd") for u_ in np.arange(1.4, WA, 1.75)]
    for u_ in (.05, 10.3): a.led(A_, u_, u_ + .30, 5.2, .10, "bleu", 2.6, a.haut - 5.4); a.led(A_, u_ + .9 * (1 if u_ < 1 else -1), u_ + .9 * (1 if u_ < 1 else -1) + .10, 5.2, .06, "bleu", 1.6, a.haut - 6.4)
    a.led(A_, .05, 10.6, a.haut - .35, .10, "bleu", 2.6, .30); G_.append(ecran(a, A_, 1.6, 9.0, 17.6, 17.6 + 7.4 * 2, .15, .6, EN + "affiche_soda.png", 5.2, "r3_ecran")); a.ens_h(A_, 1.3, 9.3, 34.6, 37.2, .1, .5, k=66, f=1.25); [a.panneau(A_, 1.4 + i * 1.62, 2.9 + i * 1.62, 38.4, 40.6, .1, .4, (0, 29, 11, 41, 2)[i], 1.) for i in range(5)]; a.ens_h(A_, 1.3, 9.3, 13.2, 15.6, .1, .5, k=29, f=1.2)
    for u_ in (2.2, 5.3, 8.4): a.lampe(A_, u_, 1.5, 33.6, 160, (1, .98, .95), (2.4, .4)); a.lampe(A_, u_, 1.6, 16.6, 90, (1, .98, .95), (2.4, .4))
    a.drapeaux(F, W - .35, 5.4, a.haut - 1, 1.4, 1.); a.toit(1.2, pub=("ga", 6.5, 34)); G_ += a.fini(vc=dict(Chaud=.3))
    a = Im("r4", 22, 15, 6, 3.6, 4.6, 11, "carreau_brun", "beton"); F, W = a.c["ga"]; a.rdcv(F, W, 1.4, n=2); a.commerce(F, W, cage=2.6, led=.3); a.bureau(*a.c["av"]); a.pignon(*a.c["dr"]); a.pignon(*a.c["ar"]); socle(a, "av", "dr", "ar"); a.drapeaux(F, W - .35, 5.4, a.haut - .5, 1.2); a.toit(1.3, pub=("av", 6, 41)); G_ += a.fini()
    a = Im("r5", 24, 26, 9, 3.7, 4.8, 12, "beton_clair", "sombre"); F, W = a.c["ga"]; a.rdcv(F, W, 1.5, n=3); a.commerce(F, W, cage=3.2, led=.4); a.trame(*a.c["av"]); a.pignon(*a.c["dr"]); a.pignon(*a.c["ar"]); socle(a, "av", "dr", "ar"); a.drapeaux(F, W - .35, 5.4, a.haut - .5, 1.5); a.toit(1.2); G_ += a.fini(); G_.append(ecran(a, a.c["av"][0], .3, 12.6, a.haut + 1.4, a.haut + 1.4 + 12.3 * 11 / 14, -.9, -.3, EN + "enseigne_rouge.png", 6, "r5_ecran")); G_.append(ecran(a, F, W - 12.6, W - .3, a.haut + 1.4, a.haut + 1.4 + 12.3 * 11 / 14, -.9, -.3, EN + "enseigne_rouge.png", 6, "r5_ecran2"))
    # --- au-dela du viaduc
    a = Im("l1", 40, 26, 8, 3.8, 5, 13, "carreau_blanc", "sombre"); F, W = a.c["av"]; a.rdcv(F, W, 1.6, n=5); a.commerce(F, W, cage=3.2, led=.3); a.rdcv(*a.c["dr"], n=3); a.commerce(*a.c["dr"], cage=3); a.pignon(*a.c["ga"]); a.pignon(*a.c["ar"]); socle(a, "ga", "ar"); a.toit(1.2); G_ += a.fini(vc=dict(Chaud=.80, Force=1.8, Allume=.66), vr=dict(Chaud=1.0, Force=3.2)); z = a.haut; G_.append(ecran(a, F, .4, 20.6, z + .6, z + 12.6, -.6, .3, EN + "ecran_tape.png", 9, "l1_ecran")); G_.append(ecran(a, F, 21.2, 39.6, z + .6, z + 12.6, -.6, .3, EN + "ecran_radio.png", 8, "l1_ecran2"))
    a = Im("q1", 30, 28, 7, 4.0, 5.4, 14, "tole_blanche", "sombre"); F, W = a.c["av"]; a.rdcv(F, W, 1.6, n=4); a.rideau(F, W); a.rdcv(*a.c["ga"], 1.6, n=3); a.commerce(*a.c["ga"], cage=0, led=.6); a.pignon(*a.c["dr"]); a.pignon(*a.c["ar"]); socle(a, "dr", "ar"); a.toit(1.2, pub=("ga", 7, 57, 1.3)); G_ += a.fini(vb=dict(Force=1.5, Chaud=.35, Allume=.85)); G_.append(ecran(a, F, 2, W - 2, 12, 12 + 26 * 9 / 16, 0, .5, EN + "ecran_lune.png", 9, "q1_ecran"))
    a = Im("mail", 46, 34, 9, 5.0, 6, 17, "carreau_blanc", "sombre"); A_, WA = a.c["av"]; [a.b.mur(a.c[c][0], 0, a.c[c][1], 0, a.haut, [], MUR) for c in a.c]
    for c in ("av", "ga"): B_, WB = a.c[c]; [a.b.boite(B_, 0, WB, 0, .05, z_, z_ + .12, MUR2, "ahb") for z_ in np.arange(11, a.haut, 5.0)]; [a.b.boite(B_, u_, u_ + .08, 0, .05, 6, a.haut, MUR2, "agd") for u_ in np.arange(5.7, WB, 5.75)]; [a.lampe(B_, u_, 2.2, a.haut + .8, 420, (1, .90, .76), (5, .5)) for u_ in np.arange(4, WB, 9)]
    a.ens_h(A_, 29, 44, a.haut - 9, a.haut - 5.6, .1, .7, k=61, f=1.2); a.toit(1.6); G_ += a.fini(); G_.append(ecran(a, A_, 1.0, 26.6, a.haut - 16.4, a.haut - 2.0, .1, .8, EN + "ecran_fluide.png", 9, "mail_ecran"))
    a = Im("tour_or", 17, 15, 27, 3.5, 6, 18, "beton_clair", "beton"); a.trame(*a.c["av"], mod=4.0, all_=.9, h=1.5); a.trame(*a.c["ga"], mod=3.6); a.pignon(*a.c["dr"], dens=.3); a.pignon(*a.c["ar"], dens=.2); [a.b.mur(a.c[c][0], 0, a.c[c][1], 0, a.rdc, [], MUR) for c in a.c]; a.toit(.6); o_ = a.fini(vb=dict(Allume=.25, Force=.9)); G_ += o_
    m_, t_, g_ = neuf("M_tour_or"); x_, y_, z_ = g_.xyz(g_.n('TexCoord').outputs['Object']); b_ = g_.n('BsdfPrincipled'); b_.inputs['Base Color'].default_value = (.5, .42, .32, 1); b_.inputs['Emission Color'].default_value = (1, .66, .34, 1); g_.lie(b_.inputs['Emission Strength'], g_.liss(z_, 0, a.haut, .62, .16) * (.7 + .3 * g_.liss(g_.ab(x_ - 8.5), 8.5, 3))); m_.cycles.emission_sampling = 'NONE'; o_[0].data.materials[MUR] = fin(m_, t_, g_, b_)
    # --- gare : trois niveaux vitres, grande enseigne
    a = Im("gare", 108, 24, 2, 4.4, 5.2, 21, "tole_blanche", "sombre"); F, W = a.c["av"]; a.rdcv(F, W, .9, n=9); a.bureau(F, W, all_=1.0, ens=0); a.rideau(*a.c["dr"]); a.b.mur(a.c["dr"][0], 0, 24, 0, a.rdc, [], MUR); a.pignon(*a.c["ga"]); a.pignon(*a.c["ar"], dens=0); socle(a, "ga", "ar")
    for u, k in ((8, 12), (52, 44), (92, 63)): a.ens_h(F, u, u + 13, a.haut - 1.0, a.haut + 1.1, .1, .5, k=k, f=1.1)
    for u in np.arange(4, W, 9.5): a.b.boite(F, u - .2, u + .2, 0, .35, 0, a.haut + .6, ALU, "agdh")
    a.toit(.8); G_ += a.fini(vb=dict(Allume=.70, Chaud=.12, Force=1.1, Largeur=3.6), vr=dict(Force=1.9, Chaud=.5))
elif grp == "centre":
    # --- rue pietonne au-dela du viaduc : "ga" sur la rue, vue en enfilade ; "av" face a la camera, visible au-dessus du voisin
    for i, (nom, P, et, mur, k) in enumerate((("t1", 13, 4, "carreau_blanc", 2), ("t2", 11, 6, "tole_blanche", 6), ("t3", 15, 5, "carreau_beige", 51), ("t4", 12, 8, "beton_clair", 29), ("t5", 16, 9, "carreau_blanc", 8), ("t6", 22, 9, "tole_blanche", 17))):
        a = Im(nom, 24, P, et, 3.6, 4.8, 60 + i, mur, "sombre"); F, W = a.c["ga"]; A_, WA = a.c["av"]; a.rdcv(F, W, 1.7, n=2); a.commerce(F, W, cage=0, led=.6); a.commerce(A_, WA, k0=max(0, et - 5), cage=0, led=.6); a.pignon(*a.c["dr"]); a.pignon(*a.c["ar"]); socle(a, "av", "dr", "ar")
        if i in (0, 2, 4): a.drapeaux(F, W - .35, 5.4, a.haut - 4 * (i % 3), 1.7, .9)
        else: a.tour_v(F, W - .6, W - .1, 6.5, a.haut - 1.5, .1, 2.0, .9); a.drapeaux(F, .5, 5.4, 11, 1.4, .8)
        if nom != "t6": a.toit(1.2, pub=("av", 6.5, k, 1.2))
        else: a.toit(1.2); G_.append(ecran(a, A_, .5, 23.5, a.haut + .8, a.haut + .8 + 23 * 9 / 16, -.6, .3, EN + "ecran_cafe.png", 9, "t6_ecran"))
        G_ += a.fini(vc=dict(Chaud=.6, Force=1.5, Allume=.85), vr=dict(Force=3))
else:
    # --- immeubles courants, toutes faces utiles
    S = {"fond1": range(0, 11), "fond2": range(11, 22)}[grp]; q = ["commerce", "bureau", "trame", "logement", "rideau"]
    for i in S:
        r.seed(i * 7 + 1); L, P, et, H = r.uniform(10, 24), r.uniform(11, 21), r.choice((5, 6, 7, 8, 9, 10, 12)), r.choice((3.2, 3.4, 3.6, 3.7)); a = Im(f"f{i:02d}", round(L, 1), round(P, 1), et, H, r.uniform(4.2, 5), 30 + i, r.choice(list(MURS)[:8]), r.choice(("sombre", "tole_grise", "beton")))
        fa = q[i % 5]; fb = r.choice(("commerce", "bureau", "trame", "pignon")); fc = r.choice(("trame", "pignon", "commerce", "bureau"))
        for c, t in (("av", fa), ("dr", fb), ("ga", fc), ("ar", "pignon")):
            F, W = a.c[c]; a.rdcv(F, W, 1.1, n=max(1, round(W / 8))) if c != "ar" else socle(a, "ar"); getattr(a, t)(F, W)
            if t in ("commerce", "bureau") and r.random() < .7: a.drapeaux(F, .1, 5.2, a.haut - .6, r.uniform(1, 1.4), .9)
        if i % 4 == 1: a.escalier(a.c["ga"][0], a.P * .3, a.P * .3 + 5.6)
        a.toit(1.1, pub=(r.choice(("av", "av", "dr", "ga")), r.uniform(4, 7), r.randrange(80)) if i % 2 == 0 else None); G_ += a.fini()
print(grp, [(o.name, len(o.data.polygons)) for o in G_]); bpy.data.libraries.write(out, set(G_), fake_user=True)
