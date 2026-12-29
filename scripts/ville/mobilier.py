# Mobilier urbain : lampadaires, feux, abris, barrieres, mats d'eclairage : python mobilier.py sortie.blend
from rail import *
bpy.ops.wm.read_factory_settings(use_empty=True) if __name__ == "__main__" else None; G_ = []
MA = lambda: [uni("U_mat", (.16, .17, .18), .35, .5), uni("U_clair", (.50, .51, .50), .35, .3, .3), lisse("U_led", (1, .96, .88), 45), uni("U_noir", (.02, .02, .022), .4), lisse("U_vert", (.05, 1, .55), 22), lisse("U_rouge", (1, .04, .02), 22), lisse("U_tube", (.70, 1, .86), 34), verre_toit(), uni("U_bois", (.22, .13, .07), .5), lisse("U_plan", (.85, .92, 1), 1.7), uni("U_vert_f", (.05, .22, .12), .35, 0, .5), lisse("U_ambre", (1, .55, .15), 9)]
def verre_toit():
    if "U_poly" in bpy.data.materials: return bpy.data.materials["U_poly"]
    m, t, g = neuf("U_poly"); b = g.n('BsdfPrincipled'); b.inputs['Base Color'].default_value = (.42, .46, .47, 1); b.inputs['Roughness'].default_value = .22; b.inputs['Subsurface Weight'].default_value = 0; tr = g.n('BsdfTranslucent'); tr.inputs[0].default_value = (.80, .86, .88, 1); x = g.n('MixShader'); x.inputs[0].default_value = .62; t.links.new(b.outputs[0], x.inputs[1]); t.links.new(tr.outputs[0], x.inputs[2]); return fin(m, t, g, x)
def lampadaire(nom, bras=(1, -1), h=9.5, l=2.2):
    m = Maille(); m.cyl(0, 0, 0, .9, .14, 0, 10); m.cyl(0, 0, .9, h, .075, 0, 10)
    for s in bras: m.tige((0, 0, h - .5), (s * l * .5, 0, h + .05), .045, 0); m.tige((s * l * .5, 0, h + .05), (s * l, 0, h + .15), .04, 0); m.boite(Fr(s * l, 0, 1, 0), -.42, .42, -.14, .14, h + .12, h + .22, 1, "arhgd"); m.q((s * l - .36, .11, h + .115), (s * l + .36, .11, h + .115), (s * l + .36, -.11, h + .115), (s * l - .36, -.11, h + .115), 2)
    G_.append(m.objet(nom, MA()))
def feu(nom, vert, bras=4.6, h=5.6):
    m = Maille(); m.cyl(0, 0, 0, h + .7, .11, 1, 10); m.tige((0, 0, h + .3), (bras, 0, h + .45), .05, 1); m.tige((0, 0, h - .1), (bras * .7, 0, h + .3), .03, 1); F = Fr(bras - .5, 0, 1, 0); m.boite(F, 0, 1.25, -.05, .2, h + .1, h + .52, 1, "arhbgd")
    for i, k in enumerate((4 if vert else 3, 3, 3 if vert else 5)): c = .23 + i * .4; m.boite(F, c - .17, c + .17, .2, .42, h + .46, h + .49, 1, "ahb"); [m.q(*[F(c + .15 * math.cos(a + b), .205, h + .31 + .15 * math.sin(a + b)) for b in (0, .785, 1.571, 2.356)], k) for a in (0, 2.356, 3.1416, 5.4978)]
    P_ = Fr(-.02, 0, 0, 1); m.boite(P_, -.2, .2, .12, .32, 2.4, 3.2, 1, "arhbgd"); m.pan(P_, -.15, .15, 2.85, 3.14, .325, 3 if not vert else 5); m.pan(P_, -.15, .15, 2.46, 2.75, .325, 4 if not vert else 3); G_.append(m.objet(nom, MA()))
def auvent(nom, l=18, w=3.0, h=2.75, genre=0):
    """quai de bus couvert : poteaux, toit translucide a nervures, tubes, bancs, panneaux d'horaires"""
    m = Maille(); I = Fr(0, 0, 1, 0); k = w / 2; m.q((0, -k, h + .25), (l, -k, h + .25), (l, 0, h + .1), (0, 0, h + .1), 7); m.q((0, 0, h + .1), (l, 0, h + .1), (l, k, h + .25), (0, k, h + .25), 7); m.boite(I, 0, l, -.12, .12, h - .06, h + .1, 1, "arhbgd")
    for s in (-1, 1): m.boite(I, 0, l, *sorted((s * k, s * (k - .07))), h + .14, h + .32, 1, "arhbgd")
    for x in np.arange(0, l + .01, 1.5): m.tige((x, -k, h + .28), (x, 0, h + .13), .03, 1); m.tige((x, 0, h + .13), (x, k, h + .28), .03, 1)
    for x in np.arange(1.2, l, 5.2): m.cyl(x, 0, 0, h, .07, 1, 8)
    for x in np.arange(.6, l - 1.2, 2.6): m.boite(Fr(x, 0, 1, 0), 0, 1.25, -.08, .08, h - .12, h - .06, 6, "arbgd")
    for i, x in enumerate(np.arange(2.2, l - 2, 5.2)): m.boite(Fr(x, 0, 1, 0), 0, 1.8, -.22, .22, .40, .46, 8, "arhbgd"); [m.boite(Fr(x + q, 0, 1, 0), -.03, .03, -.18, .18, 0, .4, 0, "agdr") for q in (.2, 1.6)]; m.boite(Fr(x + 2.35, 0, 1, 0), 0, .62, -.05, .05, .75, 2.15, 9, "arhgd")
    for s in (-1, 1): m.boite(Fr(.1, 0, 1, 0), 0, 1.5, *sorted((s * (k - .02), s * (k + .04))), h - .42, h + .06, 9 if s < 0 else 11, "arhbgd")
    G_.append(m.objet(nom, MA()))
def barriere(nom, l=12, vert=False):
    m = Maille(); c = 10 if vert else 1
    for x in np.arange(0, l + .01, 2.): m.cyl(x, 0, 0, .82, .045, c, 6)
    for z in (.42, .78): m.tige((0, 0, z), (l, 0, z), .032, c)
    G_.append(m.objet(nom, MA()))
def mat_proj(nom, h=16):
    m = Maille(); m.cyl(0, 0, 0, h, .16, 0, 10); m.boite(Fr(0, 0, 1, 0), -1.3, 1.3, -.06, .06, h, h + .12, 0, "arhbgd")
    for i in (-1, 0, 1): m.boite(Fr(i * .95, 0, 1, 0), -.34, .34, -.12, .26, h - .5, h - .02, 1, "arhgd"); m.q((i * .95 - .3, -.27, h - .46), (i * .95 + .3, -.27, h - .46), (i * .95 + .3, .05, h - .52), (i * .95 - .3, .05, h - .52), 2)
    G_.append(m.objet(nom, MA()))
def place(nom):
    """mobilier de la place : jardiniere ronde a banc, barriere de foule, cone"""
    M_ = [mat_mur("beton_clair"), uni("U_terre", (.035, .025, .018), .9), uni("U_bois", (.22, .13, .07), .5), uni("U_mat", (.16, .17, .18), .35, .5), uni("U_orange", (.80, .13, .02), .35, 0, .4), uni("U_retro", (.85, .86, .88), .25, 0, .5), uni("U_caou", (.03, .03, .03), .7), uni("U_galva", (.55, .57, .58), .34, .8), lisse("U_ruban", (1, .80, .50), 9), mat_mur("beton")]; m = Maille()
    if nom == "bac":
        m.tour(0, 0, [(2.05, 0, 0), (2.05, .10, 0), (1.95, .12, 8), (1.95, .16, 8), (2.02, .18, 0), (2.02, .46, 0), (1.62, .46, 0), (1.62, .38, 1), (.01, .44, 1)], 36)
        for i in range(36): a0, a1 = [math.radians(10 * (i + j)) for j in (.06, .94)]; m.q(*[(r * math.cos(a), r * math.sin(a), .52) for r, a in ((1.68, a0), (2.10, a0), (2.10, a1), (1.68, a1))], 2); m.q(*[(2.10 * math.cos(a), 2.10 * math.sin(a), z) for a, z in ((a0, .47), (a1, .47), (a1, .52), (a0, .52))], 2)
    if nom == "b_foule":
        for z in (.14, 1.05): m.tige((.02, 0, z), (2.28, 0, z), .019, 7)
        for x in (.02, 2.28): m.tige((x, 0, .02), (x, 0, 1.05), .019, 7)
        for x in np.arange(.14, 2.2, .115): m.tige((x, 0, .14), (x, 0, 1.05), .008, 7)
        for x in (.35, 1.95): m.tige((x, -.30, .015), (x, .30, .015), .017, 7); m.tige((x, -.30, .015), (x, 0, .14), .012, 7); m.tige((x, .30, .015), (x, 0, .14), .012, 7)
    if nom == "cone": m.boite(Fr(-.19, 0, 1, 0), 0, .38, -.19, .19, 0, .035, 6, "arhgd"); m.tour(0, 0, [(.155, .035, 4), (.150, .06, 4), (.112, .27, 4), (.110, .27, 5), (.080, .44, 5), (.079, .44, 4), (.030, .70, 4), (.018, .715, 4), (.001, .715, 4)], 18)
    if nom == "b_beton":       # glissiere en beton : profil a double pente, extremites, passages de fourches
        Q = [(-.30, 0), (-.30, .08), (-.14, .34), (-.085, .82), (.085, .82), (.14, .34), (.30, .08), (.30, 0)]; L = 1.45
        for (y0, z0), (y1, z1) in zip(Q, Q[1:]): m.q((-L, y1, z1), (-L, y0, z0), (L, y0, z0), (L, y1, z1), 9)
        for x, s_ in ((-L, 1), (L, -1)): [m.q(*[(x, y, z) for y, z in (Q[i], Q[i + 1], Q[6 - i], Q[7 - i])][::s_], 9) for i in range(3)]
        for x in (-.7, .7): [m.boite(Fr(x - .14, 0, 1, 0), 0, .28, *sorted((s_ * .299, s_ * .304)), 0, .075, 6, "ar") for s_ in (-1, 1)]
        for x in (-1.1, 1.1): m.boite(Fr(x - .05, 0, 1, 0), 0, .1, -.06, .06, .82, .90, 5, "arhgd")
    G_.append(m.objet(nom, M_))
def metro():
    """bouche de metro : tremie, marches, garde-corps vitres, verriere cintree sur arceaux, bandeau lumineux"""
    M_ = [mat_mur("carreau_blanc"), uni("U_mat", (.16, .17, .18), .35, .5), verre_toit(), lisse("U_tube", (.93, .97, 1), 30), uni("U_marche", (.30, .30, .31), .45), lisse("U_bleu", (.03, .22, .95), 5), lisse("U_plan", (.85, .92, 1), 1.7), uni("U_tactile", (.80, .55, .04), .5), uni("U_noir", (.02, .02, .022), .4)]; m = Maille(); L, W = 8.4, 3.4; F = Fr(0, 0, 1, 0)
    for i in range(16): m.boite(F, .5 + i * .32, .5 + (i + 1) * .32, -W + .3, -.3, -i * .16 - .16, -i * .16, 4, "ahbgd"); m.boite(F, .5 + i * .32, .56 + i * .32, -W + .3, -.3, -i * .16, -i * .16 + .004, 7, "ah")
    for n0, n1 in ((-.30, 0), (-W, -W + .30)): m.boite(F, 0, L, n0, n1, -3.2, .85, 0, "arhgd"); m.boite(F, -.04, L + .04, n0 - .04, n1 + .04, .85, .93, 1, "arhbgd")
    m.boite(F, L - .3, L, -W, 0, -3.2, .85, 0, "arhgd")
    n = 9
    for i in range(n):                 # arceaux et verriere
        x = .1 + (L - .2) * i / (n - 1); Q = [(x, W / 2 - (W / 2 + .05) * math.cos(math.pi * k / 10), .93 + 1.45 + .62 * math.sin(math.pi * k / 10)) for k in range(11)]
        for y in (-.02 + .06, W - .04): m.tige((x, y, .93), (x, y, 2.42), .035, 1)
        [m.tige(Q[k], Q[k + 1], .03, 1) for k in range(10)]
        if i < n - 1: x2 = .1 + (L - .2) * (i + 1) / (n - 1); [m.q(Q[k], (x2, *Q[k][1:]), (x2, *Q[k + 1][1:]), Q[k + 1], 2) for k in range(10)]; [m.q((x + .05, y, 1.0), (x2 - .05, y, 1.0), (x2 - .05, y, 2.3), (x + .05, y, 2.3), 2) for y in (.04, W - .04)]
    for y in (.8, W - .8): m.boite(Fr(.4, y, 1, 0), 0, L - .8, -.05, .05, 2.62, 2.68, 3, "arbgd")
    B_ = Fr(0, W, 0, -1); m.boite(B_, -.15, W + .15, 0, .28, 2.45, 3.12, 1, "rhbgd"); m.pan(B_, -.12, W + .12, 2.48, 3.09, .285, 5); m.pan(B_, .25, 1.0, 2.55, 3.02, .29, 6); m.pan(B_, 1.25, 3.2, 2.66, 2.91, .29, 6)
    m.boite(Fr(-1.5, -.4, 1, 0), 0, .5, -.12, .12, 0, 3.6, 1, "arhgd"); m.pan(Fr(-1.5, -.4, 1, 0), .06, .44, 2.9, 3.5, .125, 5); m.pan(Fr(-1.0, -.4, -1, 0), .06, .44, 2.9, 3.5, .125, 5); m.pan(Fr(-1.5, -.4, 1, 0), .06, .44, .9, 2.7, .125, 6); m.pan(Fr(-1.0, -.4, -1, 0), .06, .44, .9, 2.7, .125, 6)
    G_.append(m.objet("metro", M_))
if __name__ == "__main__":
    metro(); [place(n) for n in ("bac", "b_foule", "cone", "b_beton")]
    lampadaire("lamp2"); lampadaire("lamp1", (1,), 8.); feu("feu_r", False); feu("feu_v", True); auvent("auvent18"); auvent("auvent12", 12); auvent("auvent30", 30, 3.4); barriere("barr"); barriere("barr_v", 12, True); mat_proj("mat")
    print([(o.name, len(o.data.polygons)) for o in G_]); bpy.data.libraries.write(sys.argv[1], set(G_), fake_user=True)
