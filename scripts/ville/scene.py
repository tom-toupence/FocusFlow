# Assemble le coin de rue : python scene.py sortie.blend
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from angle import *
out = sys.argv[1]; bpy.ops.wm.read_factory_settings(use_empty=True); s = scene(); rnd = random.Random(12)
lib("lib_vehicules.blend"); lib("lib_rue.blend"); lib("lib_velo.blend"); lib("lib_tours.blend"); lib("lib_hk.blend"); lib("lib_gens1.blend"); lib("lib_gens2.blend"); lib("lib_gens3.blend"); lib("lib_int.blend")
# ------------------------------------------------------------------ sols mouilles
def sol(nom, a, b, ea, eb, teinte, eau=(.53, .60), marque=False, rug=.24, film=.30, joint=1.0, res="4k"):
    k = N(nom); g = k.n('NewGeometry'); pos = g.outputs["Position"]
    def tex(d, e, rot): m = k.n('Mapping'); k.met(m, 0, pos); m.inputs[2].default_value = (0, 0, rot); m.inputs[3].default_value = (1 / e,) * 3; p = f"{PH}{d}/textures/{d}_"; ex = lambda x: next(f for f in glob.glob(p + x + "_*")); return k.img(ex("diff"), m), k.img(ex("nor_gl"), m, True), k.img(ex("disp"), m, True)
    A, nA, hA = tex(a, ea, 0); B, nB, hB = tex(b, eb, .65); mel = k.rampe(k.bruit(pos, .33, 4), .46, .56); base = k.mix(mel, A, B); nor = k.mix(mel, nA, nB); haut = k.mix(mel, hA, hB)
    sale = k.rampe(k.bruit(pos, .9, 6, .65), .25, .75, .62, 1.12); base = k.mix(1, base, k.math('MULTIPLY', sale, teinte), 'MULTIPLY')
    ch = k.math('ADD', k.bruit(pos, .31, 3, .5), k.math('MULTIPLY', k.math('SUBTRACT', k.bruit(pos, 2.3, 3), .5), .16)); ch = k.math('SUBTRACT', ch, k.math('MULTIPLY', k.math('SUBTRACT', haut, .5), .10)); P = k.rampe(ch, *eau)
    if marque:
        m = k.n('Mapping'); k.met(m, 0, pos); m.inputs[1].default_value = (24 / 72, 30 / 44, 0); m.inputs[3].default_value = (1 / 72, 1 / 44, 1); mk = k.img(ENS + "marquage.png", m, True, 'CLIP'); use = k.rampe(k.math("ADD", k.math("MULTIPLY", haut, .55), k.math("MULTIPLY", k.bruit(pos, 5.5, 6, .7), .75)), .56, .74, 1, .25); mk = k.math('MULTIPLY', mk, use); base = k.mix(mk, base, (.80, .80, .76, 1)); film = k.math('SUBTRACT', film, k.math('MULTIPLY', mk, film * .45))
    n1 = k.n('NormalMap', space='WORLD', i_Strength=joint, i_Color=nor); n2 = k.n('NormalMap', space='WORLD', i_Color=nor); k.met(n2, 0, k.math('MULTIPLY', film, k.math('SUBTRACT', 1, P)))
    m = k.n('Mapping'); k.met(m, 0, pos); m.inputs[3].default_value = (.5,) * 3; n3 = k.n('NormalMap', space='WORLD', i_Strength=.42, i_Color=k.img(ENS + "ondes_n.png", m, True)); vm = k.n('Mix', data_type='VECTOR'); k.met(vm, 0, P); k.met(vm, 4, n2); k.met(vm, 5, n3); nz = k.n('VectorMath', operation='NORMALIZE'); k.met(nz, 0, vm.outputs[1])
    rg = k.math('ADD', k.math('MULTIPLY', k.math('SUBTRACT', 1, P), k.math('MULTIPLY', k.rampe(k.bruit(pos, 1.4, 5, .6), .3, .7, .65, 1.35), rug)), .025)
    p = k.n('BsdfPrincipled', i_Base_Color=base, i_Roughness=.75, i_Specular_IOR_Level=.25, i_Normal=n1, i_Coat_Weight=1.0, i_Coat_Roughness=rg, i_Coat_IOR=1.33, i_Coat_Normal=nz.outputs[0]); return k.fin(p)
M_route = sol("M_route", "asphalt_02", "worn_asphalt", 2.6, 3.4, .42, marque=True); M_trot = sol("M_trottoir", "concrete_pavers", "concrete_tiles_02", 2.0, 2.2, .50, eau=(.57, .63), rug=.20, film=.42); M_bord = sol("M_bordure", "concrete_wall_008", "concrete_wall_008", 1.6, 1.9, .55, eau=(.7, .8), rug=.28, film=.5)
def polygone(nom, pts, z, m): bm = bmesh.new(); f = bm.faces.new([bm.verts.new((*p[:2], z)) for p in pts]); f.normal_update(); f.normal.z < 0 and f.normal_flip(); return objet(nom, bm, [m])
polygone("route", [(-90, -140), (170, -140), (170, 90), (-90, 90)], 0, M_route)
G_ = [(-8.4, 60), (-8.4, 9), (-8, 7.3), (-7, 5.8), (-6, 4.6), (-4.5, 3.3), (-2.5, 2.1), (0, .9), (2, -.1), (4, -1.2), (6, -2.2), (9, -3.8)] + [tuple(st(x, 2.62)[:2]) for x in range(12, 53, 4)]
D_ = [(-7.4, -60), (-7.4, -6), (-6.6, -3.7), (-5.3, -2.7), (-2, -3), (1, -3.5), (4, -4.4)] + [tuple(st(x, -.5)[:2]) for x in range(7, 53, 5)]
def bordure(nom, pts, cote):
    bm = bmesh.new(); A, B = ruban(pts, .16, .062, cote); C = [p - Z * .09 for p in A]; v = [[bm.verts.new(p) for p in l] for l in (C, A, B)]
    for i in range(len(pts) - 1):
        for a, b in ((0, 1), (1, 2)): bm.faces.new((v[a][i], v[a][i + 1], v[b][i + 1], v[b][i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); o = objet(nom, bm, [M_bord]); b = o.modifiers.new("b", 'BEVEL'); b.width = .012; b.segments = 2; return B
Bg = bordure("bordure_g", G_, 1); Bd = bordure("bordure_d", D_, -1)
polygone("trottoir_g", Bg + [st(52, 40), Vector((-8.4, 60, 0))], .055, M_trot); polygone("trottoir_d", Bd + [st(52, -40), Vector((-7.4, -60, 0))], .055, M_trot); polygone("trottoir_f", [st(61, 60), st(61, -60), st(90, -60), st(90, 60)], .055, M_trot)
# dalles podotactiles jaunes
k = N("M_podo"); g = k.n('TexCoord'); h = k.img(ENS + "podo_h.png", g.outputs["UV"], True); bp = k.n('Bump', i_Strength=.9, i_Distance=.005, i_Height=h); k.fin(k.n('BsdfPrincipled', i_Base_Color=k.mix(k.rampe(k.bruit(k.n('NewGeometry').outputs["Position"], 3, 6, .7), .3, .75), (.55, .33, .03, 1), (.22, .15, .04, 1)), i_Roughness=.35, i_Normal=bp, i_Coat_Weight=1., i_Coat_Roughness=.12, i_Coat_IOR=1.33))
def podo(p0, p1, n):
    p0, p1 = Vector((*p0, 0)), Vector((*p1, 0)); d = (p1 - p0).normalized(); e = Vector((-d.y, d.x, 0)); q = round((p1 - p0).length / .3); bm = bmesh.new(); uv = bm.loops.layers.uv.new("UVMap")
    for i in range(q):
        for j in range(n):
            f = bm.faces.new([bm.verts.new(p0 + d * (.3 * (i + a)) + e * (.3 * (j + b)) + Z * .061) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))]); [setattr(l[uv], "uv", w) for l, w in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1)))]
    objet("podo", bm, [bpy.data.materials["M_podo"]])
podo((-7.05, 6.45), (-5.75, 4.75), 2); podo((-3.9, 3.25), (-1.9, 2.05), 2); podo((-4.9, -3.35), (-2.0, -3.5), 2)
# ------------------------------------------------------------------ le viaduc et l'izakaya (scan)
M_V = matieres(); tablier(M_V); poteaux(M_V)
k = N("M_acier"); pos = k.n('NewGeometry').outputs["Position"]; f = k.rampe(k.bruit(pos, 2.2, 8, .7), .45, .7); k.fin(k.n('BsdfPrincipled', i_Base_Color=k.mix(f, (.16, .165, .17, 1), (.10, .055, .03, 1)), i_Roughness=k.math('ADD', k.math('MULTIPLY', f, .3), .42), i_Metallic=.2))
# garde-corps et chemin de cables au-dessus de la poutre, poteaux catenaires
bm = bmesh.new(); e = -1.95
for u in np.arange(-26, 8.2, 1.5): tube(bm, uw(u, e, 5.9), uw(u, e, 7.0), .024)
for z_ in (6.35, 6.68, 7.0): tube(bm, uw(-26, e, z_), uw(8.2, e, z_), .021)
for z_, r_ in ((6.16, .05), (6.27, .035)): tube(bm, uw(-26, e - .1, z_), uw(8.2, e - .1, z_), r_)
for u in (-14, 1.5):
    for w in (1.2, 7.6): tube(bm, uw(u, w, 5.7), uw(u, w, 11.6), .11, seg=12)
    for z_ in (10.2, 11.2): tube(bm, uw(u, 1.2, z_), uw(u, 7.6, z_), .05)
for w, z_ in ((2.7, 9.4), (6.1, 9.4), (2.7, 10.4), (6.1, 10.4)): tube(bm, uw(-60, w, z_), uw(40, w, z_), .011, seg=5)
objet("catenaires", bm, [bpy.data.materials["M_acier"]])
# enseignes de l'izakaya, posees devant celles du scan
F1, F2 = 3.4, 2.6
caisson("iz_prix", (.42, 5.93), (2.62, 4.76), 2.86, 4.36, .5, ENS + "iz_prix.png", F1, "izakaya"); caisson("iz_rouge1", (-.06, 6.17), (.38, 5.94), 2.86, 4.36, .5, ENS + "iz_rouge1.png", F2, "izakaya"); caisson("iz_rouge2", (2.66, 4.73), (3.10, 4.50), 2.86, 4.36, .5, ENS + "iz_rouge2.png", F2, "izakaya")
caisson("iz_enseigne", (.08, 5.88), (3.86, 3.92), 2.19, 2.74, .22, ENS + "iz_enseigne.png", 4.4, "izakaya"); caisson("iz_panneau", (5.55, 3.90), (7.35, 2.95), 2.46, 3.38, .15, ENS + "iz_panneau.png", 1.8, "izakaya"); caisson("iz_bandeau", (4.1, 3.92), (10.2, .72), 1.98, 2.24, .12, ENS + "iz_bandeau.png", 3.0, "izakaya"); caisson("iz_menu", (4.80, 4.20), (5.38, 3.90), .82, 1.86, .10, ENS + "iz_menu.png", 2.6, "izakaya")
devantures()
def ecran(nom, c, L, H, az, img, force):
    d = Vector((-math.sin(rad(az)), math.cos(rad(az)), 0)); c = Vector(c); P0, P1 = c - d * L / 2, c + d * L / 2; P0, P1 = (P0, P1) if (P1 - P0).cross(Z).dot(Vector((math.cos(rad(az)), math.sin(rad(az)), 0))) > 0 else (P1, P0); k = N(f"LED_{nom}"); uv = k.n('TexCoord').outputs["UV"]; t = k.img(img, uv, ext='EXTEND'); b = k.n('BsdfPrincipled', i_Base_Color=(.01, .01, .012, 1), i_Roughness=.3, i_Emission_Color=t.outputs[0], i_Emission_Strength=force); k.fin(b); return caisson(nom, P0, P1, c.z - H / 2, c.z + H / 2, .7, k.m, force, "ecrans", bord=.12)
# ------------------------------------------------------------------ immeubles de la rue du fond
for nm in ("building", "floor", "glass"):
    for m in [m for m in bpy.data.materials if m.name.split(".")[0] == nm]:
        b = next((n for n in m.node_tree.nodes if n.bl_idname == 'ShaderNodeBsdfPrincipled'), None)
        if b: b.inputs["Emission Strength"].default_value = 0; b.inputs["Coat Weight"].default_value = .35; b.inputs["Coat Roughness"].default_value = .25
k = N("M_pieces"); t = k.img(ENS + "interieurs.png"); a = k.n('Attribute', attribute_name="lum"); k.fin(k.n('Emission', i_Color=k.mix(1, t.outputs[0], a.outputs["Color"], 'MULTIPLY'), i_Strength=2.6)); k.m.cycles.emission_sampling = 'NONE'
def rangee(noms, s0, front, sens):
    x_ = s0; pos = []
    for nm in noms:
        o = LIB[nm]; L, P_ = o.dimensions.x * 3, o.dimensions.y * 3; pose(nm, st(x_ + L / 2, front + sens * P_ / 2), -28 if sens > 0 else 152, 3, "ville", nouveau=f"imm_{nm}_{int(x_)}"); pos.append((x_, L, o.dimensions.z * 3)); x_ += L + .5
    return pos
Gg = rangee(["hk5", "hk1", "hk6"], 18.5, 9.2, 1); Dd = rangee(["hk2", "hk4", "hk3"], 13.5, -4.0, -1); print("rangees", Gg, Dd)
# boutiques : vraies pieces en volume derriere une vitrine
k = N("M_vitre"); fr = k.n('Fresnel', i_IOR=1.5); mx = k.n('MixShader'); k.met(mx, 0, k.math('ADD', k.math('MULTIPLY', fr, .9), .03)); k.met(mx, 1, k.n('BsdfTransparent', i_Color=(.90, .93, .92, 1))); k.met(mx, 2, k.n('BsdfGlossy', i_Roughness=.03)); k.fin(mx)
mi = LIB["int00"].data.materials[0]; im = next(n.image for n in mi.node_tree.nodes if n.bl_idname == 'ShaderNodeTexImage'); k = N(mi.name); t = k.img(im); k.fin(k.n('BsdfPrincipled', i_Base_Color=k.mix(1, t.outputs[0], (.4, .4, .4, 1), 'MULTIPLY'), i_Roughness=.5, i_Emission_Color=t.outputs[0], i_Emission_Strength=8.5)); mi.cycles.emission_sampling = 'NONE'
M_alu, M_noir = uni("M_alu", (.32, .33, .34), .32, .85), uni("M_noir", (.02, .02, .022), .35, .2)
def boutique(nom, s0, sens, front, h=3.0, bandeau=None, force=3.0):
    o = LIB[nom]; L, P_, H = o.dimensions; e = h / H; c = st(s0 + L / 2, front + sens * (P_ / 2 + .06), .06); pose(nom, c, -28 if sens > 0 else 152, (1, 1, e), "ville"); bm = bmesh.new(); n = max(2, round(L / 1.35)); q = lambda a, z_, y=0: st(s0 + a, front - sens * y, z_)
    def barre(a, b, z0, z1, p=.05):
        P2 = [q(a, 0, -.03), q(b, 0, -.03), q(b, 0, p), q(a, 0, p)]; lo, hi = [[bm.verts.new(w + Z * zz) for w in P2] for zz in (z0, z1)]; bm.faces.new(lo); bm.faces.new(hi); [bm.faces.new((lo[j], lo[(j + 1) % 4], hi[(j + 1) % 4], hi[j])) for j in range(4)]
    for i in range(n + 1): x_ = L * i / n; barre(x_ - .025, x_ + .025, .06, h)
    barre(0, L, .06, .22); barre(0, L, 2.25, 2.31); barre(0, L, h - .06, h); f = bm.faces.new([bm.verts.new(q(*p)) for p in ((0, .06), (L, .06), (L, h), (0, h))]); f.material_index = 1; bmesh.ops.recalc_face_normals(bm, faces=bm.faces); objet("vitrine", bm, [M_alu, bpy.data.materials["M_vitre"]])
    if bandeau:
        a, b = (st(s0 + .1, front - sens * .55), st(s0 + L - .1, front - sens * .55)); a, b = (a, b) if sens > 0 else (b, a); caisson("bandeau", a, b, h + .15, h + 1.05, .5 + 1.2, bandeau, force, "enseignes")
    return s0 + L
x_ = 18.2
for nm, b in (("int00", 8), ("int09", 4), ("int07", 1), ("int03", 5), ("int14", 2), ("int01", 12)): x_ = boutique(nm, x_, 1, 7.45, 3.0, ENS + f"h{b:02d}.png", rnd.uniform(3.4, 6.0)) + .35
x_ = 14.5
for nm, b in (("int17", 7), ("int18", 3), ("int04", 9), ("int05", 0), ("int09", 14)): x_ = boutique(nm, x_, -1, -2.9, 3.0, ENS + f"h{b:02d}.png", rnd.uniform(3.4, 6.0)) + .35
immeuble_angle()
A = Acc(); A.boite(17.98, 18.14, 7.42, 10.6, 0, 9.5); A.boite(17.95, 18.17, 7.38, 10.6, 3.02, 3.10, 1); A.objet("mur_bout", [bpy.data.materials["M_brique"], M_alu], -28, st(0, 0)); caisson("bout_gauche", st(17.93, 7.74), st(17.93, 6.06), 3.13, 4.08, .10, ENS + "bout.png", 3.6, "enseignes")
for i, (t0, z0, im) in enumerate(((8.55, .95, "affiche0"), (9.2, .92, "affiche2"), (7.75, 1.0, "affiche1"))): plan(f"aff_b{i}", [st(17.965, q, z) for q, z in ((t0 + .52, z0), (t0, z0), (t0, z0 + .73), (t0 + .52, z0 + .73))], papier("P_" + im, im + ".png", humide=.3))
lampe("bout_applique", st(17.5, 8.6, 2.75), st(17.95, 8.6, .6), 45, (1.2, .06), (.92, .96, 1), "lampes", etal=150)
caisson("bout_rue", st(14.42, -1.85), st(14.42, -4.25), 3.08, 4.12, .12, ENS + "h05.png", 3.6, "enseignes")
# enseignes verticales en saillie
from PIL import Image
def saillie(i, x_, sens, bord, z0, h, force):
    im = ENS + f"v{i:02d}.png"; a, b = Image.open(im).size; w = h * a / b; t0 = bord - sens * .35; t1 = t0 - sens * w; A, B = (st(x_, t0), st(x_, t1)); A, B = (A, B) if sens > 0 else (B, A); caisson(f"saillie{i}", A, B, z0, z0 + h, .24, im, force, "enseignes", True); bm = bmesh.new()
    for z_ in (z0 + h * .15, z0 + h * .85): tube(bm, st(x_ + .12, bord + sens * .6, z_), st(x_ + .12, t0, z_), .03)
    objet("bras", bm, [M_noir])
ordre = list(range(28)); rnd.shuffle(ordre); x_ = 19.5; j = 0
while x_ < 51: saillie(ordre[j % 28], x_, 1, 8.9, rnd.uniform(4.3, 5.6), rnd.uniform(2.4, 5.0), rnd.uniform(3.2, 7.0)); j += 1; x_ += rnd.uniform(2.2, 3.8)
x_ = 21
while x_ < 40: saillie(ordre[(j + 5) % 28], x_, 1, 8.9, rnd.uniform(9.5, 10.5) + (x_ - 21) * .30, rnd.uniform(3.6, 5.5), rnd.uniform(1.8, 3.4)); j += 1; x_ += rnd.uniform(2.6, 4.2)
x_ = 16
while x_ < 51: saillie(ordre[j % 28], x_, -1, -3.7, rnd.uniform(4.3, 5.6), rnd.uniform(2.4, 4.6), rnd.uniform(3.2, 7.0)); j += 1; x_ += rnd.uniform(2.6, 4.2)
# ------------------------------------------------------------------ fond : tours et ecran geant au bout de la rue
for nm, t0 in (("hk4", 4.2), ("hk6", -11.5), ("hk1", 20)): o = LIB[nm]; pose(nm, st(62.5 + o.dimensions.y * 1.5, t0), -118, 3, "ville", nouveau=f"fond_{nm}")
ecran("ecran_a", st(61.5, 2.6, 26.2), 17.0, 9.56, 152, ENS + "ecran_fluide.png", 1.9); ecran("ecran_b", st(61.6, .6, 5.6), 4.6, 8.2, 152, ENS + "ecran_the.png", 1.9); ecran("ecran_c", st(61.6, 6.6, 6.0), 6.6, 3.7, 152, ENS + "ecran_tape.png", 2.4)
pose("t_singapour", st(150, 30), -28, 1, "ville"); pose("t_londres", (190, -8, 0), 20, 1, "ville"); pose("t_atlanta", (235, 40, 0), 60, .65, "ville")
# ------------------------------------------------------------------ vehicules et passants
me = LIB["berline"].data; bm = bmesh.new(); bm.from_mesh(me); iw = [i for i, m in enumerate(me.materials) if m.name.startswith("berline.wheel_42a")][0]      # embleme de marque retire
F_ = [f for f in bm.faces if f.material_index == iw and f.calc_center_median().x < -2.36 and abs(f.calc_center_median().y) < .085 and .922 < f.calc_center_median().z < 1.01]; print("embleme", len(F_)); bmesh.ops.delete(bm, geom=F_, context='FACES'); bm.to_mesh(me); bm.free()
pose("taxi", st(11.5, 1.05), 152); pose("berline", (-9.2, -5.6, 0), -90)
def feu(nom, col, f):
    m = bpy.data.materials[nom]; p = next(n for n in m.node_tree.nodes if n.bl_idname == 'ShaderNodeBsdfPrincipled'); 
    if p.inputs["Emission Color"].is_linked: m.node_tree.links.remove(p.inputs["Emission Color"].links[0])
    p.inputs["Emission Color"].default_value = (*col, 1); p.inputs["Emission Strength"].default_value = f
pose("feu", (-6.3, 4.35, .05), -3); feu("feu.RedTrafficLight", (1, .045, .02), 14); ev = 1.76 / 6.41; pose("velo", st(3.3, 6.45, .06), 66, ev); pose("velo", st(-4.55, 7.45, .06), 45, ev)
q = LIB["distrib_a"].data.copy(); LIB["distrib_c"] = bpy.data.objects.new("distrib_c", q)
for i, m in enumerate(q.materials): q.materials[i] = m.copy()
def eclaire(nom, z0, f, teinte=.5):
    """vitrine eclairee : facade avant au-dessus de z0"""
    for m in LIB[nom].data.materials:
        nt = m.node_tree; p = next(n for n in nt.nodes if n.bl_idname == 'ShaderNodeBsdfPrincipled'); L_ = p.inputs["Base Color"].links
        if not L_: continue
        src = L_[0].from_socket; n = nt.nodes.new
        if teinte != .5: h = n('ShaderNodeHueSaturation'); h.inputs["Hue"].default_value = teinte; h.inputs["Saturation"].default_value = .55; h.inputs["Value"].default_value = .8; nt.links.new(src, h.inputs["Color"]); src = h.outputs[0]; nt.links.new(src, p.inputs["Base Color"])
        c = n('ShaderNodeTexCoord'); a, b = n('ShaderNodeSeparateXYZ'), n('ShaderNodeSeparateXYZ'); nt.links.new(c.outputs["Object"], a.inputs[0]); nt.links.new(c.outputs["Normal"], b.inputs[0]); g, k_, x_ = [n('ShaderNodeMath') for _ in range(3)]; g.operation = 'GREATER_THAN'; g.inputs[1].default_value = z0; k_.operation = 'GREATER_THAN'; k_.inputs[1].default_value = .6; x_.operation = 'MULTIPLY_ADD'; nt.links.new(a.outputs[2], g.inputs[0]); nt.links.new(b.outputs[0], k_.inputs[0]); y_ = n('ShaderNodeMath'); y_.operation = 'MULTIPLY'; nt.links.new(g.outputs[0], y_.inputs[0]); nt.links.new(k_.outputs[0], y_.inputs[1]); nt.links.new(y_.outputs[0], x_.inputs[0]); x_.inputs[1].default_value = f; x_.inputs[2].default_value = .04; nt.links.new(x_.outputs[0], p.inputs["Emission Strength"]); nt.links.new(src, p.inputs["Emission Color"]); p.inputs["Coat Weight"].default_value = .5; p.inputs["Coat Roughness"].default_value = .06
eclaire("distrib_a", .80, 1.9); eclaire("distrib_b", .80, 1.7); eclaire("distrib_c", .80, 2.3, .15)
charge_ph("water_manhole_cover", "plaque"); dm = LIB["plaque"].dimensions; print("plaque", [round(x, 3) for x in dm]); [pose("plaque", (x, y, -dm.z + .012), a, .66 / max(dm.x, dm.y)) for x, y, a in ((-12.6, .9, 20), (-5.6, -.75, 70), (-14.6, 6.6, 0))]
pose("distrib_c", st(-5.95, 7.62, .06), -118)
feu("taxi.f_light", (1, .90, .72), 26); feu("berline.s210_lowhi", (1, .03, .015), 16)
p = next(n for n in bpy.data.materials["berline.s210_body"].node_tree.nodes if n.bl_idname == 'ShaderNodeBsdfPrincipled'); p.inputs["Base Color"].default_value = (.012, .015, .022, 1); p.inputs["Metallic"].default_value = .3; p.inputs["Roughness"].default_value = .32; p.inputs["Coat Weight"].default_value = 1; p.inputs["Coat Roughness"].default_value = .04
ax = Vector((math.cos(rad(152)), math.sin(rad(152)), 0)); la = Vector((-ax.y, ax.x, 0)); c0 = st(11.5, 1.05); a, b = c0 + ax * -.05 - la * .24, c0 + ax * -.05 + la * .24; a, b = (a, b) if (b - a).cross(Z).dot(ax) > 0 else (b, a); caisson("taxi_toit", a, b, 1.55, 1.70, .13, ENS + "taxi_toit.png", 5, "phares", True, cadre=(.8, .78, .7), bord=.01)
a, b = c0 + ax * .80 - la * .52, c0 + ax * .80 - la * .20; a, b = (a, b) if (b - a).cross(Z).dot(ax) > 0 else (b, a); caisson("taxi_libre", a, b, 1.03, 1.13, .03, ENS + "taxi_libre.png", 9, "phares", bord=.006)
G2 = [("homme1", (-11.3, 4.15), -9, 0), ("carla2", (-5.7, 6.0), -12, 1), ("claudia1", (-1.5, -.2), 158, 0), ("eric1", (-2.9, 1.55), 128, 0), ("carla1", (-.75, -5.75), -70, 1), ("claudia1", st(8.5, 4.6), -30, 1), ("homme2", st(15.5, 5.3), 118, 1), ("eric2", (.1, -5.6), 100, 1), ("carla1", st(20, -1.6), -28, 1), ("homme1", st(23, 4.7), 150, 1), ("claudia1", st(27, 3.9), 152, 1), ("homme3", st(29, -1.5), 152, 1), ("eric1", st(33, 5.0), -28, 1), ("carla1", st(37, 4.3), 152, 1), ("homme1", st(41, -1.3), -28, 1), ("homme3", st(45, 4.8), 152, 1), ("claudia1", st(17.5, 4.2), -28, 1), ("homme1", st(52, 1.5), 60, 0), ("carla2", st(55, 3.5), -120, 0), ("homme2", st(56, 0), 90, 0)]
for nm, p, az, tr in G2: zz = .055 * tr; e_ = rnd.uniform(.95, 1.03) if nm.startswith("homme") else 1; pose(nm, (*p[:2], zz), az, e_); pose(nm + "_pp", (*p[:2], zz), az, e_)
for m in bpy.data.materials:      # vetements plus sombres, mouilles
    if "_rigged_" in m.name or m.name.split(".")[0][:-1] == "homme":
        p = next((n for n in m.node_tree.nodes if n.bl_idname == 'ShaderNodeBsdfPrincipled'), None)
        if p and p.inputs["Base Color"].is_linked: l = p.inputs["Base Color"].links[0].from_socket; q = m.node_tree.nodes.new('ShaderNodeMix'); q.data_type = 'RGBA'; q.blend_type = 'MULTIPLY'; q.inputs[0].default_value = 1; f_ = .45 if "homme" not in m.name else .8; q.inputs[7].default_value = (f_, f_, f_ * 1.05, 1) if "Topmat" not in m.name else {'homme1': (.40, .40, .45, 1), 'homme2': (1.9, 1.5, 1.05, 1), 'homme3': (.30, .28, .30, 1)}[m.name.split('.')[0]]; m.node_tree.links.new(l, q.inputs[6]); m.node_tree.links.new(q.outputs[2], p.inputs["Base Color"]); p.inputs["Coat Weight"].default_value = .05; p.inputs["Coat Roughness"].default_value = .4; p.inputs["Roughness"].links or setattr(p.inputs["Roughness"], "default_value", .72)
k = N("pp_toile"); co = k.n('TexCoord').outputs["Object"]; vo = k.n('TexVoronoi', i_Vector=co, i_Scale=70); vo2 = k.n('TexVoronoi', i_Vector=co, i_Scale=28); go = k.math('MAXIMUM', k.rampe(vo.outputs[0], .16, .26, 1, 0), k.rampe(vo2.outputs[0], .10, .16, 1, 0)); go = k.math('MULTIPLY', go, k.rampe(k.bruit(co, 5, 3), .40, .55)); bp = k.n('Bump', i_Strength=.8, i_Distance=.004, i_Height=go)
fr = k.n('LayerWeight', i_Blend=.42); mx = k.n('MixShader'); k.met(mx, 0, k.math('ADD', k.math('ADD', k.math('MULTIPLY', fr.outputs[1], .55), .20), k.math('MULTIPLY', go, .45), clamp=True)); k.met(mx, 1, k.n('BsdfTransparent', i_Color=(.86, .90, .92, 1))); m2 = k.n('MixShader', i_0=.55); k.met(m2, 1, k.n('BsdfGlossy', i_Roughness=.10, i_Normal=bp)); k.met(m2, 2, k.n('BsdfTranslucent', i_Color=(.95, .97, 1, 1))); k.met(mx, 2, m2); k.fin(mx)
for a, col, r_, m_ in (("pp_metal", (.55, .56, .58), .25, 1), ("pp_crosse", (.75, .77, .8), .3, 0)): k = N(a); k.fin(k.n('BsdfPrincipled', i_Base_Color=(*col, 1), i_Roughness=r_, i_Metallic=m_))
for m in list(bpy.data.materials):
    b = m.name.split(".")[0]
    if b in ("pp_toile", "pp_metal", "pp_crosse") and m.name != b: m.user_remap(bpy.data.materials[b])
pose("distrib_a", (-.35, -7.0, .055), 165); pose("distrib_b", (.05, -8.4, .055), 165); pose("poteau", st(20, 3.1, .05), -28)
# ------------------------------------------------------------------ lumieres
charge_ph("industrial_wall_lamp", "applique"); print("applique", [round(x, 2) for x in LIB["applique"].dimensions]); pose("applique", st(-5.1, 8.12, 2.9), 152); lampe("applique", st(-5.1, 7.55, 2.95), st(-5.1, 7.9, 0), 60, (.18,), (1, .62, .30), "lampes", etal=150)
lampe("iz_int", (2.6, 4.75, 1.5), (-1, 0, .6), 95, (3.2, 1.6), (1, .62, .32), "izakaya", etal=150); lampe("iz_haut", (1.7, 4.9, 2.15), (.2, 2.4, 0), 40, (3.4, .25), (1, .72, .45), "izakaya")
M_tube = emis("M_tube", (.80, .97, .93), 16); bm = bmesh.new()
for i, (u, w) in enumerate(((-7.5, 1.6), (-4.0, 4.4), (-1.2, 1.6), (2.4, 4.4), (4.6, 1.6), (-10.5, 4.4), (1.6, 7.6), (-3, 7.6))):
    for d_ in (-.05, .05): tube(bm, uw(u - .6, w + d_, 4.86), uw(u + .6, w + d_, 4.86), .015, 1)
    P_ = [uw(u + a, w + b) for a, b in ((-.64, -.11), (.64, -.11), (.64, .11), (-.64, .11))]; lo, hi = [[bm.verts.new(p + Z * q) for p in P_] for q in (4.885, 4.955)]; bm.faces.new(lo[::-1]); bm.faces.new(hi); [bm.faces.new((lo[q], lo[(q + 1) % 4], hi[(q + 1) % 4], hi[q])) for q in range(4)]; lampe(f"tube{i}", uw(u, w, 4.83), uw(u, w, 0), 26, (1.2, .14), (.80, .97, .93), "lampes")
objet("reglettes", bm, [uni("M_blanc", (.7, .7, .7), .4), M_tube], "lampes"); M_tube.cycles.emission_sampling = 'NONE' 
lampe("dos_a", (-38, 14, 13), (-4, 2, 3), 1700, (11, 7), (.55, .75, 1), "ecrans"); lampe("dos_b", (-34, -16, 15), (-2, -3, 4), 1500, (9, 9), (1, .45, .72), "ecrans"); lampe("dos_c", (-30, 1, 11), (-6, 3, 2), 420, (4, 4), (1, .82, .6), "lampes")
for sg in (-1, 1): p = st(11.5 - 2.36, 1.05 + sg * .58, .68); lampe(f"phare{sg}", p, st(-8, 1.05 + sg * 1.2, -.2), 26, (.13,), (1, .93, .80), "phares", etal=70)
w = bpy.data.worlds.new("ciel"); s.world = w; w.use_nodes = True; nt = w.node_tree; e = nt.nodes.new('ShaderNodeTexEnvironment'); e.image = image(R_ + "assets/hdri/modern_buildings_night_4k.exr"); bg = nt.nodes["Background"]; nt.links.new(e.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = .22; w.lightgroup = "ciel"; b2 = nt.nodes.new('ShaderNodeBackground'); b2.inputs[0].default_value = (.010, .011, .018, 1); b2.inputs[1].default_value = 1; lp = nt.nodes.new('ShaderNodeLightPath'); mx = nt.nodes.new('ShaderNodeMixShader'); nt.links.new(lp.outputs["Is Camera Ray"], mx.inputs[0]); nt.links.new(bg.outputs[0], mx.inputs[1]); nt.links.new(b2.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], next(n for n in nt.nodes if n.bl_idname == 'ShaderNodeOutputWorld').inputs[0])
# ------------------------------------------------------------------ camera, rendu
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); s.collection.objects.link(cam); s.camera = cam; cam.location = (-19.5, 5.2, 1.6); cam.rotation_euler = (rad(95), 0, rad(-16 - 90)); cam.data.lens = 35; cam.data.clip_end = 2000; cam.data.dof.use_dof = True; cam.data.dof.focus_distance = 11.5; cam.data.dof.aperture_fstop = 1.6; cam.data.dof.aperture_blades = 9
bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); k = N("M_brume"); v = k.n('VolumePrincipled'); k.met(v, "Density", .0045); k.met(v, "Anisotropy", .55); k.met(v, "Color", (.9, .94, 1, 1)); k.t.links.new(v.outputs[0], k.out.inputs[1]); o = objet("brume", bm, [k.m]); o.scale = (330, 220, 70); o.location = (120, -10, 34)
for g in ("izakaya", "enseignes", "ecrans", "phares", "lampes", "ville", "ciel"): s.view_layers[0].lightgroups.add(name=g)
s.render.engine = 'CYCLES'; bpy.ops.wm.save_as_mainfile(filepath=out, compress=False); print("objets", len(s.objects), "faces", sum(len(o.data.polygons) for o in s.objects if o.type == 'MESH'))
