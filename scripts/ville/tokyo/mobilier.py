# Mobilier urbain : lampadaires, feux, abris, barrieres, mats d'eclairage : python mobilier.py sortie.blend
from rail import *
bpy.ops.wm.read_factory_settings(use_empty=True) if __name__ == "__main__" else None; G_ = []
MA = lambda: [uni("U_mat", (.16, .17, .18), .35, .5), uni("U_clair", (.50, .51, .50), .35, .3, .3), lisse("U_led", (1, .96, .88), 45), uni("U_noir", (.02, .02, .022), .4), lisse("U_vert", (.05, 1, .55), 22), lisse("U_rouge", (1, .04, .02), 22), lisse("U_tube", (.93, .97, 1), 14), verre_toit(), uni("U_bois", (.22, .13, .07), .5), lisse("U_plan", (.85, .92, 1), 2.6), uni("U_vert_f", (.05, .22, .12), .35, 0, .5), lisse("U_ambre", (1, .55, .15), 9)]
def verre_toit():
    if "U_poly" in bpy.data.materials: return bpy.data.materials["U_poly"]
    m, t, g = neuf("U_poly"); b = g.n('BsdfPrincipled'); b.inputs['Base Color'].default_value = (.42, .46, .47, 1); b.inputs['Roughness'].default_value = .22; b.inputs['Subsurface Weight'].default_value = 0; tr = g.n('BsdfTranslucent'); tr.inputs[0].default_value = (.55, .60, .62, 1); x = g.n('MixShader'); x.inputs[0].default_value = .35; t.links.new(b.outputs[0], x.inputs[1]); t.links.new(tr.outputs[0], x.inputs[2]); return fin(m, t, g, x)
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
if __name__ == "__main__":
    lampadaire("lamp2"); lampadaire("lamp1", (1,), 8.); feu("feu_r", False); feu("feu_v", True); auvent("auvent18"); auvent("auvent12", 12); auvent("auvent30", 30, 3.4); barriere("barr"); barriere("barr_v", 12, True); mat_proj("mat")
    print([(o.name, len(o.data.polygons)) for o in G_]); bpy.data.libraries.write(sys.argv[1], set(G_), fake_user=True)
