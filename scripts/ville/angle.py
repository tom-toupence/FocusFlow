# Petit immeuble d'angle : carrelage, vitrines en profondeur, enseignes, ecran sur le toit
from devanture import *
P0 = Vector((1.55, -7.75, 0)); DA = Vector((-.582, -.813, 0)).normalized(); NA = DA.cross(Z); RZ = math.degrees(math.atan2(DA.y, DA.x)); LA = 5.6
def an(x, y, z): return P0 + DA * x - NA * y + Z * z      # y < 0 : vers la rue
def carrelage(nom, c1, c2, joint, l=.108, h=.054):
    k = N(nom); co = k.n('TexCoord').outputs["Object"]; s = k.n('SeparateXYZ', i_0=co); v = k.n('CombineXYZ', i_0=k.math('ADD', s.outputs[0], s.outputs[1]), i_1=s.outputs[2]); b = k.n('TexBrick', offset=.5); k.met(b, "Vector", v); [k.met(b, a, q) for a, q in (("Color1", (*c1, 1)), ("Color2", (*c2, 1)), ("Mortar", (*joint, 1)), ("Scale", 1.0), ("Mortar Size", .0035), ("Mortar Smooth", .25), ("Bias", -.1), ("Brick Width", l), ("Row Height", h))]; m = k.n('Mapping'); k.met(m, 0, co); m.inputs[3].default_value = (2.4, 2.4, .32); sale = k.rampe(k.bruit(m, 1.1, 7, .66), .34, .70, 1, .38); base = k.mix(1, b.outputs[0], sale, 'MULTIPLY'); bp = k.n('Bump', i_Strength=.5, i_Distance=.004, i_Height=b.outputs[1]); bp.invert = True
    return k.fin(k.n('BsdfPrincipled', i_Base_Color=base, i_Roughness=k.math('ADD', .22, k.math('MULTIPLY', b.outputs[1], .5)), i_Normal=bp, i_Coat_Weight=.5, i_Coat_Roughness=.10))
def immeuble_angle():
    car = carrelage("M_carrelage", (.34, .285, .225), (.25, .205, .16), (.085, .08, .075)); alu = uni("M_alu", (.32, .33, .34), .32, .85); noir, rid, ver = [bpy.data.materials[n] for n in ("M_noir", "M_rideau", "M_vitre")]; bet = bpy.data.materials["M_beton"]; A = Acc(); L = LA; H = 7.35
    # murs : rez-de-chaussee ouvert, etage perce de trois baies
    A.boite(0, .30, 0, .4, 0, 3.55); A.boite(5.30, L, 0, .4, 0, 3.55); A.boite(2.32, 2.56, 0, .4, 0, 2.6); A.boite(0, L, 0, .3, 2.5, 3.78); A.boite(0, L, 0, .3, 5.36, H)
    baies = [(.46, 1.56), (1.64, 2.74), (2.82, 3.92)]; xs = [0] + [q for b in baies for q in b] + [L]
    for a, b in zip(xs[::2], xs[1::2]): A.boite(a, b, 0, .3, 3.78, 5.36)
    A.boite(0, .2, .3, 7, 0, H); A.boite(L - .2, L, .3, 7, 0, H); A.boite(0, L, 6.8, 7, 0, H); A.boite(0, L, .3, 7, H - .5, H - .3, 3); A.boite(0, L, .3, 7, 3.40, 3.58, 3); A.boite(0, L, .3, 7, .0, .10, 3)
    A.boite(-.06, L + .06, -.07, .36, H, H + .09, 1); A.boite(-.02, L + .02, -.03, .02, 3.56, 3.62, 1)
    for a, b in baies:      # chassis alu, traverse, appui
        for q0, q1, z0, z1 in ((a, a + .05, 3.78, 5.36), (b - .05, b, 3.78, 5.36), (a, b, 3.78, 3.84), (a, b, 5.30, 5.36), (a, b, 4.90, 4.94), ((a + b) / 2 - .02, (a + b) / 2 + .02, 3.78, 4.92)): A.boite(q0, q1, .05, .12, z0, z1, 1)
        A.boite(a - .04, b + .04, -.07, .1, 3.72, 3.78, 1)
    # rez-de-chaussee : rideau baisse a gauche, porte et baie du ramen a droite
    A.boite(.30, 2.32, .16, .19, .02, 2.3, 4); A.boite(.26, 2.36, -.02, .26, 2.28, 2.52, 1)
    for q in (2.56, 3.42, 4.28, 5.26): A.boite(q, q + .045, .08, .14, .02, 2.42, 1)
    for z0, z1 in ((.02, .12), (2.36, 2.44), (.86, .90)): A.boite(2.56, 5.30, .08, .14, z0, z1, 1)
    A.boite(4.32, 5.26, .06, .16, .12, .86, 2)
    A.objet("angle_murs", [car, alu, noir, bet, rid], RZ, P0)
    bm = bmesh.new(); [bm.faces.new([bm.verts.new(an(x, .10, z)) for x, z in ((a, z0), (b, z0), (b, z1), (a, z1))]) for a, b, z0, z1 in [(*b, 3.8, 5.34) for b in baies] + [(2.58, 5.28, .1, 2.4)]]; objet("angle_vitres", bm, [ver])
    # vraies pieces : cafe a l'etage, bar a ramen en bas
    for nm, f in (("int01", 1.5), ("int07", 3.0)):
        q = LIB[nm].data.copy(); m = q.materials[0].copy(); q.materials[0] = m; b = next(n for n in m.node_tree.nodes if n.bl_idname == 'ShaderNodeBsdfPrincipled'); b.inputs["Emission Strength"].default_value = f; m.cycles.emission_sampling = 'NONE'; LIB[nm + "a"] = bpy.data.objects.new(nm + "a", q)
    o = LIB["int01"].dimensions; e = 5.2 / o.x; pose("int01a", an(L / 2 - .3, .34 + o.y * e / 2 + .5, 3.60), RZ, (e, e, 1.75 / o.z * 1.15), "ville"); o = LIB["int07"].dimensions; e = 4.4 / o.x; pose("int07a", an(3.75, .40 + o.y * e / 2 + .35, .10), RZ, (e, e, 2.45 / o.z), "ville")
    M_b = emis("M_boule", (1, .70, .40), 22); M_b.cycles.emission_sampling = 'NONE'
    for x, y, z in ((.95, .75, 4.86), (2.2, .8, 4.80), (3.35, .72, 4.88), (3.05, .75, 2.05), (3.95, .8, 2.02), (4.75, .7, 2.06)): bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=14, v_segments=9, radius=.075); o = objet("boule", bm, [M_b], "ville", True); o.location = an(x, y, z); bm = bmesh.new(); tube(bm, an(x, y, z + .07), an(x, y, z + .55), .006, 0); objet("fil", bm, [noir])
    lampe("angle_cafe", an(2.2, .55, 5.2), an(2.2, 1.6, 3.7), 22, (3.2, .3), (1, .74, .48), "ville"); lampe("angle_ramen", an(3.9, .5, 2.3), an(3.7, -1.6, 0), 80, (2.2, .4), (1, .80, .56), "ville", etal=150)
    # enseignes
    caisson("angle_haut", an(.12, -.02, 0), an(5.48, -.02, 0), 2.56, 3.53, .02 + .20, ENS + "angle0.png", 2.6, "enseignes"); caisson("angle_bas", an(.46, -.24, 0), an(3.92, -.24, 0), 5.52, 6.18, .22, ENS + "angle1.png", 3.0, "enseignes"); caisson("pile", an(4.24, -.28, 0), an(5.20, -.28, 0), 3.72, 7.30, .26, ENS + "pile.png", 2.9, "enseignes", bord=.02)
    noren_a("noren_ramen", 2.66, 4.24, -.10, 1.62, 2.24, "noren3")
    # climatiseurs, descente, cables, affiches
    bm = bmesh.new(); tube(bm, an(.10, -.08, .1), an(.10, -.08, 7.3), .05); tube(bm, an(.24, -.06, 3.6), an(.24, -.06, 7.3), .02); tube(bm, an(.0, -.05, 6.42), an(4.2, -.05, 6.42), .016); tube(bm, an(4.05, -.05, 3.6), an(4.05, -.05, 6.42), .016)
    for z in (1.2, 2.4, 3.6, 4.8, 6.0): tube(bm, an(.03, -.08, z), an(.17, -.08, z), .058, 1)
    objet("angle_tuyaux", bm, [bpy.data.materials["M_charpente"], alu]); pose("clim", an(1.35, -.28, 6.40), RZ, .92); pose("clim", an(3.1, -.28, 6.40), RZ, .92)
    for i, (x, w, z, h, im) in enumerate(((.62, .52, .95, .73, "affiche1"), (1.30, .52, .98, .73, "affiche0"), (4.42, .36, .98, .5, "affiche3"))): plan(f"aff_a{i}", [an(q, .05 if i == 2 else .155, r) for q, r in ((x, z), (x + w, z), (x + w, z + h), (x, z + h))], papier("P_" + im, im + ".png", humide=.3))
    # ecran publicitaire sur le toit
    ecran_("ecran_toit", an(2.75, .35, 9.18), 5.9, 3.28, ENS + "ecran_radio.png", 1.9); bm = bmesh.new()
    for x in (.3, 1.9, 3.6, 5.2): tube(bm, an(x, 1.2, 7.2), an(x, 1.2, 10.7), .06); tube(bm, an(x, 1.2, 10.2), an(x, 3.1, 7.2), .045); [tube(bm, an(x, 1.2, z), an(x, .95, z), .04) for z in (7.8, 9.2, 10.5)]
    for z in (7.45, 9.0, 10.6): tube(bm, an(.1, 1.2, z), an(5.4, 1.2, z), .04)
    objet("chevalet", bm, [bpy.data.materials["M_charpente"]])
def ecran_(nom, c, L, H, img, force):
    k = N(f"LED_{nom}"); uv = k.n('TexCoord').outputs["UV"]; t = k.img(img, uv, ext='EXTEND'); k.fin(k.n('BsdfPrincipled', i_Base_Color=(.012, .012, .014, 1), i_Roughness=.28, i_Emission_Color=t.outputs[0], i_Emission_Strength=force)); c = Vector(c); return caisson(nom, c - DA * L / 2, c + DA * L / 2, c.z - H / 2, c.z + H / 2, .55, k.m, force, "ecrans", bord=.10)
def noren_a(nom, x0, x1, y, z0, z1, img, pans=4):
    r = random.Random(8); m = papier("N_" + img, img + ".png", trans=.35, rug=.8); bm = bmesh.new(); L = bm.loops.layers.uv.new("UVMap"); l_ = (x1 - x0) / pans
    for i in range(pans):
        n, q = 14, 10; ph, am, bal = r.uniform(0, 6), r.uniform(.012, .03), r.uniform(-.04, .05); a0, a1 = x0 + l_ * i + .008, x0 + l_ * (i + 1) - .008; V = [[bm.verts.new(an(a0 + (a1 - a0) * u / n, y - am * math.sin(ph + u / n * 7) * (1 - v / q) - bal * (1 - v / q) ** 1.5, z0 + (z1 - z0) * v / q)) for u in range(n + 1)] for v in range(q + 1)]
        for v in range(q):
            for u in range(n): f = bm.faces.new((V[v][u], V[v][u + 1], V[v + 1][u + 1], V[v + 1][u])); [setattr(l[L], "uv", ((i + a / n) / pans, b / q)) for l, (a, b) in zip(f.loops, ((u, v), (u + 1, v), (u + 1, v + 1), (u, v + 1)))]
    objet(nom, bm, [m], None, True); bm = bmesh.new(); tube(bm, an(x0 - .06, y, z1), an(x1 + .06, y, z1), .014); objet(nom + "_barre", bm, [bpy.data.materials["M_bois"]])
