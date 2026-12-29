# Devantures sous le viaduc : izakaya, petit restaurant, rideau de fer, mur de brique
from viaduc import *
def papier(nom, img, trans=.0, em=0, rug=.55, humide=.0):
    if nom in bpy.data.materials: return bpy.data.materials[nom]
    k = N(nom); t = k.img(ENS + img, ext='EXTEND'); b = k.n('BsdfPrincipled', i_Base_Color=t.outputs[0], i_Roughness=rug, i_Coat_Weight=humide, i_Coat_Roughness=.15, i_Emission_Color=t.outputs[0], i_Emission_Strength=em)
    if not trans: return k.fin(b)
    mx = k.n('MixShader', i_0=trans); k.met(mx, 1, b); k.met(mx, 2, k.n('BsdfTranslucent', i_Color=t.outputs[0])); return k.fin(mx)
def plan(nom, P, m, groupe=None, uv=((0, 0), (1, 0), (1, 1), (0, 1))):
    bm = bmesh.new(); L = bm.loops.layers.uv.new("UVMap"); f = bm.faces.new([bm.verts.new(p) for p in P]); [setattr(l[L], "uv", w) for l, w in zip(f.loops, uv)]; return objet(nom, bm, [m], groupe)
def affiche(nom, s0, s1, t, z0, z1, img, em=0, groupe=None, rot=0): return plan(nom, [st(a, t, z) for a, z in ((s0, z0), (s1, z0 + rot), (s1, z1 + rot), (s0, z1))], papier("P_" + img, img + ".png", em=em, humide=.3), groupe)
def lanterne(nom, p, r, h, img, force, groupe="izakaya", az=0):
    """lanterne de papier : cotes, coiffes noires, cordon"""
    k = N(f"L_{img}_{force:g}") if f"L_{img}_{force:g}" not in bpy.data.materials else None
    if k: t = k.img(ENS + img + ".png"); g = k.n('TexCoord').outputs["Generated"]; z = k.n('SeparateXYZ', i_0=g).outputs[2]; e = k.math('MULTIPLY', force, k.math('SUBTRACT', 1.25, k.math('MULTIPLY', k.math('ABSOLUTE', k.math('SUBTRACT', z, .45)), 1.5))); b = k.n('BsdfPrincipled', i_Base_Color=k.mix(1, t, (.5, .5, .5, 1), 'MULTIPLY'), i_Roughness=.4, i_Emission_Color=t.outputs[0], i_Emission_Strength=e, i_Coat_Weight=.3, i_Coat_Roughness=.2); k.fin(b); k.m.cycles.emission_sampling = 'NONE'
    m = bpy.data.materials[f"L_{img}_{force:g}"]; n, q = 40, 68; bm = bmesh.new(); L = bm.loops.layers.uv.new("UVMap"); V = []
    for j in range(q + 1):
        v = j / q; a = (v - .5) * 2; R = r * (max(0, 1 - abs(a) ** 2.6) ** .5 * .62 + .38) * (1 - .016 * (math.cos(v * 2 * math.pi * 17) > .3)); V.append([bm.verts.new((R * math.cos(i * 2 * math.pi / n), R * math.sin(i * 2 * math.pi / n), (v - .5) * h)) for i in range(n)])
    for j in range(q):
        for i in range(n):
            f = bm.faces.new((V[j][i], V[j][(i + 1) % n], V[j + 1][(i + 1) % n], V[j + 1][i])); [setattr(l[L], "uv", w) for l, w in zip(f.loops, ((i / n, j / q), ((i + 1) / n, j / q), ((i + 1) / n, (j + 1) / q), (i / n, (j + 1) / q)))]
    for z0, z1, R in ((-h / 2 - .035, -h / 2 + .012, r * .40), (h / 2 - .012, h / 2 + .035, r * .40)):
        W_ = [[bm.verts.new((R * math.cos(i * 2 * math.pi / n), R * math.sin(i * 2 * math.pi / n), z)) for i in range(n)] for z in (z0, z1)]
        for f in [bm.faces.new((W_[0][i], W_[0][(i + 1) % n], W_[1][(i + 1) % n], W_[1][i])) for i in range(n)] + [bm.faces.new(W_[0]), bm.faces.new(W_[1])]: f.material_index = 1
    i0 = len(bm.faces); tube(bm, Vector((0, 0, h / 2)), Vector((0, 0, h / 2 + .22)), .006, 1); o = objet(nom, bm, [m, bpy.data.materials["M_noir"]], groupe, True); o.location = p; o.rotation_euler = (0, 0, rad(az)); return o
def noren(nom, s0, s1, t, z0, z1, img, pans=4, seed=0):
    r = random.Random(seed); m = papier("N_" + img, img + ".png", trans=.35, rug=.8); bm = bmesh.new(); L = bm.loops.layers.uv.new("UVMap"); l_ = (s1 - s0) / pans
    for i in range(pans):
        n, q = 14, 10; ph, am, bal = r.uniform(0, 6), r.uniform(.012, .03), r.uniform(-.04, .05); a0, a1 = s0 + l_ * i + .008, s0 + l_ * (i + 1) - .008; V = [[bm.verts.new(st(a0 + (a1 - a0) * u / n, t - am * math.sin(ph + u / n * 7) * (1 - v / q) - bal * (1 - v / q) ** 1.5, z0 + (z1 - z0) * v / q)) for u in range(n + 1)] for v in range(q + 1)]
        for v in range(q):
            for u in range(n): f = bm.faces.new((V[v][u], V[v][u + 1], V[v + 1][u + 1], V[v + 1][u])); [setattr(l[L], "uv", ((i + a / n) / pans, b / q)) for l, (a, b) in zip(f.loops, ((u, v), (u + 1, v), (u + 1, v + 1), (u, v + 1)))]
    objet(nom, bm, [m], None, True); bm = bmesh.new(); tube(bm, st(s0 - .08, t, z1), st(s1 + .08, t, z1), .014); objet(nom + "_barre", bm, [bpy.data.materials["M_bois"]])
def charge_ph(d, nom, res="2k"):
    """modele Poly Haven : toutes ses pieces jointes en un objet"""
    f = f"{PH}{d}/{d}_{res}.blend"
    with bpy.data.libraries.load(f) as (a, b): b.objects = a.objects
    L = [o for o in b.objects if o and o.type == 'MESH']; dep = bpy.context.evaluated_depsgraph_get(); bm = bmesh.new(); mats = []; [scene().collection.objects.link(o) for o in L]; bpy.context.view_layer.update()
    for o in L:
        me = o.data.copy(); me.transform(o.matrix_world); idx = []
        for m in me.materials: mats.append(m) if m not in mats else None; idx.append(mats.index(m))
        mi = np.empty(len(me.polygons), int); me.polygons.foreach_get("material_index", mi); me.polygons.foreach_set("material_index", np.array(idx)[mi] if idx else mi); bm.from_mesh(me)
    [bpy.data.objects.remove(o) for o in L]; me = bpy.data.meshes.new(nom); bm.to_mesh(me); bm.free(); [me.materials.append(m) for m in mats]; c = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", c); c = c.reshape(-1, 3); lo, hi = c.min(0), c.max(0); me.transform(Matrix.Translation((-(lo[0] + hi[0]) / 2, -(lo[1] + hi[1]) / 2, -lo[2]))); LIB[nom] = bpy.data.objects.new(nom, me); return hi - lo
def devantures():
    k = N("M_bois"); co = k.n('TexCoord').outputs["Object"]; m = k.n('Mapping'); k.met(m, 0, co); m.inputs[3].default_value = (14, 14, .9); v = k.bruit(m, 1.6, 7, .65); k.fin(k.n('BsdfPrincipled', i_Base_Color=k.mix(k.rampe(v, .3, .7), (.030, .016, .009, 1), (.115, .058, .027, 1)), i_Roughness=.42, i_Coat_Weight=.35, i_Coat_Roughness=.2, i_Normal=k.n('Bump', i_Strength=.25, i_Distance=.004, i_Height=v)))
    uni("M_noir", (.02, .02, .022), .35, .2); bois, noir, brique, ondu, beton = [bpy.data.materials[n] for n in ("M_bois", "M_noir", "M_brique", "M_ondulee", "M_beton")]
    k = N("M_rideau"); co = k.n('TexCoord').outputs["Object"]; t = tx(k, co, "painted_metal_shutter", 1.7); z = k.n('SeparateXYZ', i_0=co).outputs[2]; k.fin(k.n('BsdfPrincipled', i_Base_Color=k.mix(1, t, k.rampe(k.bruit(co, 1.4, 6, .65), .3, .75, .75, .30), 'MULTIPLY'), i_Roughness=.38, i_Metallic=.3, i_Normal=k.n('Bump', i_Strength=.9, i_Distance=.012, i_Height=k.math('SINE', k.math('MULTIPLY', z, 78)))))
    A = Acc(); F = 7.35      # plan des devantures (t), repere s,t
    # mur de brique et pilastre a gauche, bandeau de tole au-dessus des enseignes, plafond
    A.boite(-16, -3.92, 8.15, 8.6, 0, 5.4, 2); A.boite(-3.92, -3.70, 7.25, 8.6, 0, 5.4, 4); A.boite(-3.7, 14, F + .02, F + .10, 2.76, 5.4, 3)
    for x in np.arange(-3.6, 14, .20): A.boite(x, x + .10, F - .012, F + .02, 2.76, 5.4, 3)
    A.boite(-3.7, 14, F - .02, F + 1.6, 2.16, 2.22, 0); A.boite(-3.7, 14, 9.2, 9.3, 0, 2.3, 1); A.boite(-3.7, 14, 6.95, 9.2, 0, .09, 4)
    # izakaya : poteaux, soubassement, portes coulissantes a croisillons
    for x in (-3.70, -2.72, -.70, 1.02): A.boite(x, x + .12, F - .02, F + .12, .09, 2.18, 0)
    def croisillons(s0, s1, t, z0, z1, nx, nz, e=.022):
        A.boite(s0, s0 + .05, t, t + .04, z0, z1); A.boite(s1 - .05, s1, t, t + .04, z0, z1); A.boite(s0, s1, t, t + .04, z0, z0 + .06); A.boite(s0, s1, t, t + .04, z1 - .06, z1)
        for i in range(1, nx): x = s0 + (s1 - s0) * i / nx; A.boite(x - e / 2, x + e / 2, t + .005, t + .035, z0, z1)
        for i in range(1, nz): z = z0 + (z1 - z0) * i / nz; A.boite(s0, s1, t + .008, t + .032, z - e / 2, z + e / 2)
    for i, x in enumerate((-2.60, -1.65)): croisillons(x, x + .95, F + .02 + .05 * (i % 2), .12, 2.14, 6, 3); A.boite(x, x + .95, F + .03 + .05 * (i % 2), F + .05 + .05 * (i % 2), .12, .62)
    A.boite(-3.6, -2.7, F, F + .06, .09, 2.18, 0); A.boite(-.58, 1.02, F, F + .06, .09, .92, 0); A.boite(-.62, 1.06, F - .14, F + .10, .90, .95, 0); croisillons(-.58, 1.02, F + .02, .95, 2.14, 12, 1, .018)
    # restaurant voisin
    for x in (1.35, 2.35, 4.55): A.boite(x, x + .12, F - .02, F + .12, .09, 2.18, 0)
    croisillons(1.47, 2.35, F + .02, .12, 2.14, 9, 1, .016); A.boite(2.47, 4.55, F, F + .06, .09, .80, 0); croisillons(2.47, 4.55, F + .02, .80, 2.14, 24, 1, .020); A.boite(1.14, 1.35, F - .01, F + .1, .09, 2.18, 1)
    # rideau de fer ferme, coffre et coulisses
    
    for q in (4.75, 7.85, 10.95): A.boite(q + .10, q + 2.85, F + .05, F + .08, .09, 2.16, 5); A.boite(q, q + 2.95, F - .16, F + .1, 2.16, 2.50, 1); [A.boite(x, x + .07, F - .02, F + .1, .09, 2.2, 1) for x in (q + .05, q + 2.83)]; A.boite(q - .13, q + .05, F - .03, F + .12, .09, 2.5, 4)
    A.objet("devantures", [bois, noir, brique, ondu, beton, bpy.data.materials["M_rideau"]], -28, O)
    # interieurs photographies derriere les croisillons (Poly Haven, CC0)
    k = N("M_verre_d"); mx = k.n('MixShader', i_0=.10); k.met(mx, 1, k.n('BsdfTransparent', i_Color=(.92, .92, .88, 1))); k.met(mx, 2, k.n('BsdfGlossy', i_Roughness=.12)); k.fin(mx); [plan(f"vitre_d{i}", [st(a, F + .045, z) for a, z in ((x0, .12), (x1, .12), (x1, 2.14), (x0, 2.14))], bpy.data.materials["M_verre_d"]) for i, (x0, x1) in enumerate(((-2.6, 1.02), (1.47, 4.55)))]
    for nm, s0, s1, im, f in (("iz_fond1", -3.3, -.9, 5, 2.4), ("iz_fond2", -1.0, 1.4, 0, 2.6), ("rest_fond1", 1.4, 3.2, 3, 1.7), ("rest_fond2", 3.0, 4.8, 6, 2.1)): o = plan(nm, [st(a, F + 1.05, z) for a, z in ((s0, .0), (s1, .0), (s1, 2.3), (s0, 2.3))], emis(f"F_{nm}", (1, 1, 1), f), "izakaya"); k = N(f"F_{nm}"); t = k.img(ENS + f"int{im}.png"); k.fin(k.n('Emission', i_Color=k.mix(1, t, (1, .80, .56, 1), 'MULTIPLY'), i_Strength=f)); k.m.cycles.emission_sampling = 'NONE'
    noren("noren_iz", -2.55, -.74, F - .10, 1.50, 2.08, "noren0", 4, 3); noren("noren_mo", 1.45, 2.36, F - .10, 1.55, 2.08, "noren1", 3, 5)
    affiche("menu_bandes", -.55, 1.0, F - .035, 1.62, 2.12, "menu_bandes", .25, "izakaya"); affiche("affiche3", -3.52, -2.80, F - .012, .98, 1.98, "affiche3", .15, "izakaya"); affiche("affiche1", 5.2, 5.72, F + .044, .95, 1.68, "affiche1"); affiche("affiche0", 5.86, 6.40, F + .044, .92, 1.68, "affiche0", rot=.012)
    lanterne("lant1", st(-2.70, 6.92, 1.66), .235, .66, "lanterne0", 3.6, az=-150); lanterne("lant2", st(-.62, 6.92, 1.66), .235, .66, "lanterne0", 3.6, az=-160)
    for i, x in enumerate(np.arange(2.62, 4.6, .46)): lanterne(f"lantp{i}", st(x, 6.86, 1.78), .125, .33, "lanterne1" if i % 2 else "lanterne2", 3.0, az=-150 + 9 * i)
    # objets devant : caisses de biere, tableau, velos, climatiseurs, tuyaux
    d1, d2, d3, d4 = charge_ph("plastic_crate_01", "caisse1"), charge_ph("plastic_crate_02", "caisse2"), charge_ph("standing_chalkboard_01", "ardoise"), charge_ph("exterior_aircon_unit", "clim"); print("tailles", d1.round(2), d2.round(2), d3.round(2), d4.round(2))
    r = random.Random(3); z = .06
    for x, t_, n in ((-3.35, 6.85, 4), (-2.95, 6.72, 2), (4.72, 6.9, 5)):
        for i in range(n): nm, dz = (("caisse1", d1[2]) if (i + n) % 3 else ("caisse2", d2[2])); pose(nm, st(x + r.uniform(-.02, .02), t_ + r.uniform(-.02, .02), .06 + i * dz * .96), -28 + r.uniform(-7, 7) + (90 if d1[0] < d1[1] else 0))
    pose("ardoise", st(1.18, 6.35, .06), 62); pose("ens_cube", st(-3.62, 6.35, .06), 158, .95)
    for x, z_ in ((-6.0, 2.75), (-6.0, 3.55), (5.4, 2.95), (6.7, 2.95), (8.4, 2.95)): t_ = 7.92 if x < -4 else F - .28; pose("clim", st(x, t_, z_), 152)
    bm = bmesh.new()
    for x, r_ in ((-4.35, .055), (-4.52, .03), (-4.62, .03)): tube(bm, st(x, 8.08, .1), st(x, 8.08, 4.7), r_)
    objet("tuyaux", bm, [bpy.data.materials["M_charpente"]])
    affiche("affiche2", -5.25, -4.75, 8.135, 1.25, 1.95, "affiche2")
    # plaque du pont et hauteur limitee, sur la poutre
    L = lambda u, w, z: uw(u, w, z); plan("plaque_pont", [L(u, -1.205, z) for u, z in ((-5.0, 4.62), (-3.98, 4.62), (-3.98, 4.93), (-5.0, 4.93))], papier("P_plaque", "plaque_pont.png", humide=.3)); bm = bmesh.new(); lu = bm.loops.layers.uv.new("UVMap"); V = [(math.cos(a), math.sin(a)) for a in np.arange(40) * math.pi / 20]; f = bm.faces.new([bm.verts.new(L(-.1 + .33 * a, -2.13, 5.60 + .33 * b)) for a, b in V]); [setattr(l[lu], "uv", (.5 + .5 * a, .5 + .5 * b)) for l, (a, b) in zip(f.loops, V)]; objet("limite", bm, [papier("P_limite", "limite.png", humide=.5, em=.12)])
