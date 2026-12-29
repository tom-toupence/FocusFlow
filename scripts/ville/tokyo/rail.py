# Viaduc, quais couverts, catenaire et trains, dans le repere de l'avenue (x = t, y = s)
from immeuble import *
import random
def lisse(nom, col, f, rug=.4):
    """matiere eclairee par elle-meme"""
    if nom in bpy.data.materials: return bpy.data.materials[nom]
    m, t, g = neuf(nom); b = g.n('BsdfPrincipled'); b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rug; b.inputs['Emission Color'].default_value = (*col, 1); b.inputs['Emission Strength'].default_value = f; return fin(m, t, g, b)
def viaduc(x0=-300, x1=250, y0=165, y1=186, pont=(-19.5, 19.5), z=7.4):
    """tablier, murs lateraux, poutre metallique raidie au-dessus de l'avenue, piles, voies et ballast"""
    m = Maille(); I = Fr(0, 0, 1, 0); BET, AC, BAL, RAIL, TRAV, SOU = range(6); AV, AR = Fr(0, y0, 1, 0), Fr(0, y1, -1, 0); L = y1 - y0
    m.q((x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z), BAL); m.q((x0, y1, z - 1.3), (x1, y1, z - 1.3), (x1, y0, z - 1.3), (x0, y0, z - 1.3), SOU)
    for a, b in ((x0, pont[0]), (pont[1], x1)):          # parapets beton avec panneaux
        for F, u0, u1 in ((AV, a, b), (AR, -b, -a)):
            m.boite(F, u0, u1, -.3, 0, z - 1.3, z + 1.25, BET, "arhgd"); m.boite(F, u0, u1, -.35, .12, z + 1.25, z + 1.4, BET, "arhb"); m.boite(F, u0, u1, 0, .18, z - 1.3, z - .9, BET, "ahb")
            for u in np.arange(u0, u1, 2.5): m.boite(F, u - .06, u + .06, 0, .07, z - .9, z + 1.25, BET, "agd")
        for x in np.arange(a + 2, b - 1, 11.5):          # piles
            for y in (y0 + 2.2, y1 - 2.2): m.boite(Fr(x, y, 1, 0), -.7, .7, -.7, .7, 0, z - 2.1, BET, "arvgd")
            m.boite(Fr(x, y0, 1, 0), -.7, .7, -L, 0, z - 2.1, z - 1.3, BET, "arbgd")
    for F, s in ((AV, 1), (AR, -1)):                      # poutre rivetee
        u0, u1 = sorted((pont[0] * s, pont[1] * s)); m.boite(F, u0, u1, -.12, 0, z - 1.9, z + 1.7, AC, "arhbgd"); m.boite(F, u0, u1, -.4, .32, z + 1.62, z + 1.75, AC, "arhbgd"); m.boite(F, u0, u1, -.4, .32, z - 1.98, z - 1.84, AC, "arhbgd")
        for u in np.arange(u0, u1 + .1, 1.55): m.boite(F, u - .05, u + .05, 0, .26, z - 1.84, z + 1.62, AC, "agd")
    for x in np.arange(pont[0], pont[1], 3.1): m.boite(Fr(x, y0, 1, 0), -.15, .15, -L, 0, z - 1.95, z - 1.3, AC, "arbgd")
    for q in (-14.5, 14.5):
        for y in np.arange(y0 + 1.5, y1, 5.8): m.cyl(q, y, 0, z - 1.9, .42, AC)
    V = [y0 + 2.9, y0 + 6.7, y0 + 14.3, y0 + 18.1]
    for y in V:
        for x in np.arange(x0, x1, 1.1): m.boite(Fr(x, y, 1, 0), 0, .24, -1.25, 1.25, z, z + .10, TRAV, "ahr")
        for d in (-.5335, .5335): m.boite(Fr(0, y + d, 1, 0), x0, x1, -.035, .035, z + .1, z + .27, RAIL, "ahr")
    for x in np.arange(x0 + 7, x1, 42):                   # portiques de catenaire
        for y in (y0 + .7, y1 - .7): m.tige((x, y, z), (x, y, z + 7.2), .11, AC)
        for h in (6.2, 6.9): m.tige((x, y0 + .7, z + h), (x, y1 - .7, z + h), .05, AC)
        for i in range(12): a = y0 + .7 + (L - 1.4) * i / 12; b = y0 + .7 + (L - 1.4) * (i + 1) / 12; m.tige((x, a, z + (6.2, 6.9)[i % 2]), (x, b, z + (6.9, 6.2)[i % 2]), .03, AC)
        for y in V: m.tige((x, y, z + 6.2), (x, y, z + 5.5), .04, AC)
    for y in V: m.tige((x0, y, z + 5.0), (x1, y, z + 5.0), .018, SOU); m.tige((x0, y, z + 5.9), (x1, y, z + 5.9), .018, SOU)
    return m.objet("viaduc", [mat_mur("beton"), uni("R_acier", (.055, .075, .07), .42, .3, .3), uni("R_ballast", (.055, .05, .046), .8), uni("R_rail", (.42, .40, .38), .25, 1), uni("R_trav", (.10, .098, .092), .7), uni("R_sous", (.05, .05, .052), .6)])
def quai(nom, x0, x1, y, l=7.6, z=7.4, ha=8.45, r=None):
    """quai central couvert : dalle, poteaux, toiture en ailes de mouette, tubes lumineux ; toit nervure vu d'en haut"""
    r = r or random.Random(3); m, e = Maille(), Maille(); I = Fr(0, y, 1, 0); h = l / 2; T = 12.2; m.boite(I, x0, x1, -h, h, z, ha, 0, "arhgd")
    for s in (-1, 1): m.boite(I, x0, x1, *sorted((s * (h - .9), s * (h - .55))), ha, ha + .01, 1, "h"); m.boite(I, x0, x1, *sorted((s * (h - .12), s * h)), ha, ha + .012, 2, "h")
    for x in np.arange(x0 + 3, x1, 7.5): m.cyl(x, y, ha, T, .16, 3, 10); [m.tige((x, y, T - .5), (x, y + s * (h + .4), T + .35), .07, 3) for s in (-1, 1)]
    n = int((x1 - x0) / .75)
    for s in (-1, 1):                                     # deux pans releves, nervures
        a, b = (y, T), (y + s * (h + .9), T + .55); m.q(*(((x0, a[0], a[1]), (x1, a[0], a[1]), (x1, b[0], b[1]), (x0, b[0], b[1])) if s > 0 else ((x1, a[0], a[1]), (x0, a[0], a[1]), (x0, b[0], b[1]), (x1, b[0], b[1]))), 4); m.boite(Fr(0, b[0], 1, 0), x0, x1, *((-.12, 0) if s > 0 else (0, .12)), b[1] - .16, b[1] + .06, 3, "arhbgd")
        for i in range(n + 1): x = x0 + (x1 - x0) * i / n; m.tige((x, a[0] + s * .1, a[1] + .05), (x, b[0], b[1] + .05), .035, 4)
        for x in np.arange(x0 + 1.5, x1 - 2, 3.75): e.boite(Fr(x, y + s * 2.1, 1, 0), 0, 1.25, -.06, .06, T + .02, T + .10, 0, "arbgd", k=1)
    m.boite(I, x0, x1, -.35, .35, T + .02, T + .10, 3, "ah")
    for x in np.arange(x0 + 9, x1 - 6, 19): w = r.choice((3.2, 4.6)); m.boite(Fr(x, y, 1, 0), 0, w, -1.1, 1.1, ha, ha + 2.4, 5, "arhgd"); e.boite(Fr(x, y, 1, 0), .15, w - .15, 1.1, 1.14, ha + .8, ha + 2.1, 0, "a", k=.35); e.boite(Fr(x, y, 1, 0), .15, w - .15, -1.14, -1.1, ha + .8, ha + 2.1, 0, "r", k=.35); e.boite(Fr(x + w + 1.5, y, 1, 0), 0, 2.6, -.12, .12, T - 1.0, T - .55, 0, "arbh", k=.5)
    o = m.objet(nom, [mat_mur("beton_clair"), uni("R_tact", (.62, .43, .03), .5), uni("R_blanc", (.7, .7, .68), .5), uni("R_ivoire", (.45, .46, .44), .4, .2, .3), toiture("R_toit"), uni("R_kiosque", (.25, .27, .28), .4, .3)]); q = e.objet(nom + "_e", [diode("R_tube", 16)]); return o, q
def toiture(nom, c=(.17, .19, .20)):
    """tole nervuree mouillee, rouille et coulures"""
    if nom in bpy.data.materials: return bpy.data.materials[nom]
    m, t, g = neuf(nom); tc = g.n('TexCoord'); n = g.n('TexNoise'); n.inputs['Scale'].default_value = .5; n.inputs['Detail'].default_value = 7; t.links.new(tc.outputs['Object'], n.inputs['Vector']); f = X(g, n.outputs[0]); b = g.n('BsdfPrincipled'); t.links.new(g.mix(g.liss(f, .45, .7), (*c, 1), (c[0] * .6, c[1] * .5, c[2] * .42, 1)), b.inputs['Base Color']); g.lie(b.inputs['Roughness'], g.liss(f, .3, .7, .16, .42)); b.inputs['Metallic'].default_value = .2; return fin(m, t, g, b)
def voiture(nom, tete=0, c=(.02, .42, .38)):
    """caisse de train de 19,5 m : tole inox, portes, vitres, toit equipe ; tete = cabine (+1 avant, -1 arriere)"""
    L, W, zb, zt = 19.5, 2.95, 1.05, 3.65; m = Maille(); h = W / 2; INOX, VIT, NO, COUL, TOIT, POR, PH_, FE_, GRI = range(9)
    P = [1.6 + i * 4.86 for i in range(4)]; D = lambda p: (p, p + 1.3)
    for F, s in ((Fr(0, -h, 1, 0), 1), (Fr(L, h, -1, 0), -1)):
        T = [D(p) for p in P]; T = T if s > 0 else sorted((L - b, L - a) for a, b in T); V_ = [(T[i][1] + .55, T[i + 1][0] - .55) for i in range(3)] + [(.35, T[0][0] - .35), (T[-1][1] + .35, L - .35)]; tr = [(a, b, zb + .95, zb + 1.85) for a, b in V_] + [(a, b, zb + .05, zb + 1.98) for a, b in T]; m.mur(F, 0, L, zb, zt - .35, tr, INOX)
        for a, b in V_: m.pan(F, a, b, zb + .95, zb + 1.85, -.03, VIT)
        for a, b in T: m.boite(F, a, b, -.06, -.04, zb + .05, zb + 1.98, POR, "a"); c_ = (a + b) / 2; [m.pan(F, q, q + .42, zb + .95, zb + 1.8, -.035, VIT) for q in (a + .12, c_ + .10)]; m.boite(F, c_ - .012, c_ + .012, -.05, -.035, zb + .05, zb + 1.98, NO, "a")
        U = [0, *[x for t in T for x in t], L]; [m.boite(F, U[i], U[i + 1], 0, .008, zb + .62, zb + .84, COUL, "a") for i in range(0, len(U), 2)]; m.boite(F, 0, L, 0, .008, zt - .52, zt - .40, COUL, "a"); m.boite(F, .1, L - .1, -.35, -.15, zb - .55, zb, NO, "abgd")
    A = [(-h, zt - .35), (-h + .10, zt - .12), (-h + .42, zt), (h - .42, zt), (h - .10, zt - .12), (h, zt - .35)]
    for (y0, z0), (y1, z1) in zip(A, A[1:]): m.q((0, y0, z0), (L, y0, z0), (L, y1, z1), (0, y1, z1), TOIT)
    for x, s in ((0, -1), (L, 1)):
        F = Fr(x, h * -s, 0, s) if s > 0 else Fr(0, h, 0, -1); t_ = (tete > 0 and s > 0) or (tete < 0 and s < 0); m.pan(F, 0, W, zb - .1, zt - .35, 0, NO if t_ else INOX); m.q(*[(F(u, 0, z)) for u, z in ((0, zt - .35), (W, zt - .35), (W - .42, zt), (.42, zt))], INOX)
        if t_: m.pan(F, .2, W - .2, zb + 1.05, zb + 2.0, .02, VIT); m.boite(F, 0, W, 0, .03, zb - .1, zb + .75, COUL, "ah"); [m.boite(F, a, a + .3, .03, .06, zb + .45, zb + .62, PH_ if tete > 0 else FE_, "a") for a in (.22, W - .52)]; m.boite(F, .7, W - .7, .02, .05, zt - .62, zt - .42, 9, "a")
    for x in (3.2, 8.4, 13.6): m.boite(Fr(x, 0, 1, 0), 0, 2.8, -.75, .75, zt, zt + .32, GRI, "arhgd"); [m.boite(Fr(x + .25 + i * .6, 0, 1, 0), 0, .42, -.6, .6, zt + .32, zt + .335, NO, "h") for i in range(4)]
    for x in (2.6, 16.2):
        for d in (-1.05, 1.05): [m.boite(Fr(x + d, 0, 1, 0), -.43, .43, *sorted((s * .62, s * .75)), .17, 1.0, NO, "argd") for s in (-1, 1)]
        m.boite(Fr(x, 0, 1, 0), -1.7, 1.7, -1.0, 1.0, .45, .85, NO, "arbgd")
    int_ = vitre("R_vitre_train", rug=.06, Etage=4., Base=0., Largeur=2.4, Profondeur=2.6, Allume=2.5, Chaud=.12, Force=2.4); o = m.objet(nom, [uni("R_inox", (.52, .54, .55), .28, .75), int_, uni("R_noir", (.02, .02, .022), .4), uni("R_bande", c, .3, 0, .5), uni("R_toit_t", (.20, .21, .22), .38, .3), uni("R_porte", (.60, .62, .63), .3, .6), lisse("R_phare", (1, .95, .85), 60), lisse("R_feu", (1, .03, .02), 14), uni("R_clim", (.36, .37, .37), .5, .2), lisse("R_girouette", (1, .55, .12), 5)]); return o
if __name__ == "__main__":
    bpy.ops.wm.read_factory_settings(use_empty=True); G_ = [viaduc(), *quai("quai1", -225, -27, 175.5), voiture("train_a", 1), voiture("train_m", 0), voiture("train_z", -1)]; print([(o.name, len(o.data.polygons)) for o in G_]); bpy.data.libraries.write(sys.argv[1], set(G_), fake_user=True)
