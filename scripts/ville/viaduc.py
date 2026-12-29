# Viaduc ferroviaire en acier rivete, modelise piece par piece (cotes relevees sur le scan de Kanda)
from base import *
class Acc:
    """accumulateur de maillage : tout est en repere local (metres)"""
    def __init__(s): s.v, s.f, s.m, s.d, s.n = [], [], [], [], 0
    def add(s, V, F, m=0, d=None): V = np.asarray(V, float); s.v.append(V); s.f += [tuple(i + s.n for i in q) for q in F]; s.m += [m] * len(F); s.d.append(np.zeros(len(V)) if d is None else np.asarray(d, float)); s.n += len(V)
    def boite(s, u0, u1, w0, w1, z0, z1, m=0, d=None):
        V = [(u, w, z) for z in (z0, z1) for u, w in ((u0, w0), (u1, w0), (u1, w1), (u0, w1))]; s.add(V, [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], m, None if d is None else [d(*p) for p in V])
    def barre(s, p0, p1, l, e, n, m=0):
        """plat : largeur l, epaisseur e suivant la normale n"""
        p0, p1, n = (np.asarray(q, float) for q in (p0, p1, n)); a = p1 - p0; a /= np.linalg.norm(a); n = n - a * (n @ a); n /= np.linalg.norm(n); b = np.cross(n, a); V = [p + b * i * l / 2 + n * j * e for p in (p0, p1) for i, j in ((-1, 0), (1, 0), (1, 1), (-1, 1))]; s.add(V, [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], m)
    def corniere(s, p0, p1, c, e, n1, n2, m=0):
        """L : une aile de normale n1 (s'etend vers n2), l'autre de normale n2 (s'etend vers n1)"""
        p0, p1, n1, n2 = (np.asarray(q, float) for q in (p0, p1, n1, n2)); s.barre(p0 + n2 * c / 2, p1 + n2 * c / 2, c, e, n1, m); s.barre(p0 + n1 * c / 2, p1 + n1 * c / 2, c, e, n2, m)
    def rivets(s, P, n, r=.015, m=0):
        P = np.asarray(P, float).reshape(-1, 3); n = np.asarray(n, float); n /= np.linalg.norm(n); a = np.cross(n, (0, 0, 1) if abs(n[2]) < .9 else (1, 0, 0)); a /= np.linalg.norm(a); b = np.cross(n, a); k = 7; t = np.arange(k) * 2 * np.pi / k; c = np.cos(t)[:, None] * a + np.sin(t)[:, None] * b; D = np.vstack([c * r, c * r * .72 + n * r * .55, [n * r * .78]]); F0 = [(i, (i + 1) % k, k + (i + 1) % k, k + i) for i in range(k)] + [(k + i, k + (i + 1) % k, 2 * k) for i in range(k)]
        V = (P[:, None] + D[None]).reshape(-1, 3); s.add(V, [tuple(i + j * len(D) for i in q) for j in range(len(P)) for q in F0], m)
    def objet(s, nom, mats, rz=0, loc=(0, 0, 0), groupe=None):
        me = bpy.data.meshes.new(nom); me.from_pydata(np.vstack(s.v).tolist(), [], s.f); [me.materials.append(m) for m in mats]; me.polygons.foreach_set("material_index", s.m); a = me.attributes.new("diag", 'FLOAT', 'POINT'); a.data.foreach_set("value", np.concatenate(s.d).astype(np.float32)); me.update(); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(nom, me); o.rotation_euler = (0, 0, rad(rz)); o.location = loc; scene().collection.objects.link(o)
        if groupe: o.lightgroup = groupe
        return o
def tx(k, co, d, ech, sorte="diff", nc=False, rot=0):
    p = next(f for f in glob.glob(f"{PH}{d}/textures/{d}_{sorte}_*")); m = k.n('Mapping'); k.met(m, 0, co); m.inputs[3].default_value = (1 / ech,) * 3; m.inputs[2].default_value = (0, 0, rot); q = k.img(p, m, nc); q.projection = 'BOX'; q.projection_blend = .12; return q
def matieres():
    # acier peint gris-vert, coulures et rouille, face exterieure mouillee
    k = N("M_charpente"); co = k.n('TexCoord').outputs["Object"]; A = k.n('HueSaturation', i_Saturation=.30, i_Value=2.1, i_Color=tx(k, co, "green_metal_rust", 2.3)); C = k.n('SeparateColor', i_0=tx(k, co, "rusty_painted_metal", 2.7)); coul = k.rampe(C.outputs[0], .05, .22, 1, 0); m = k.n('Mapping'); k.met(m, 0, co); m.inputs[3].default_value = (3.2, 3.2, .35); suie = k.rampe(k.bruit(m, 1.0, 6, .62), .42, .70); fin_ = k.bruit(co, 9, 8, .72); rouille = k.rampe(k.math('ADD', fin_, k.math('MULTIPLY', coul, .22)), .60, .74)
    base = k.mix(k.math('MULTIPLY', suie, .72), A, (.030, .029, .028, 1)); base = k.mix(k.math('MULTIPLY', coul, .8), base, (.030, .021, .017, 1)); base = k.mix(rouille, base, (.105, .040, .016, 1)); h = k.math('ADD', k.math('MULTIPLY', fin_, .6), k.math('MULTIPLY', rouille, -.35)); bp = k.n('Bump', i_Strength=.32, i_Distance=.006, i_Height=h); rg = k.math('ADD', .30, k.math('MULTIPLY', k.math('MAXIMUM', rouille, k.math('MULTIPLY', suie, .7)), .42)); k.fin(k.n('BsdfPrincipled', i_Base_Color=base, i_Roughness=rg, i_Specular_IOR_Level=.5, i_Normal=bp, i_Coat_Weight=.35, i_Coat_Roughness=.22))
    # rayures de danger jaunes et noires, ecaillees
    k = N("M_tigre"); co = k.n('TexCoord').outputs["Object"]; d = k.n('Attribute', attribute_name="diag").outputs["Fac"]; f = k.math('FRACT', k.math('DIVIDE', d, .40)); b = k.math('SUBTRACT', k.rampe(f, .0, .02), k.rampe(f, .5, .52)); n = k.bruit(co, 7, 8, .75); us = k.rampe(n, .58, .66); sale = k.rampe(k.bruit(co, 1.7, 6, .65), .35, .72, 1, .42); base = k.mix(b, (.020, .020, .021, 1), (.74, .40, .025, 1)); base = k.mix(1, base, sale, 'MULTIPLY'); base = k.mix(us, base, (.11, .065, .04, 1)); k.fin(k.n('BsdfPrincipled', i_Base_Color=base, i_Roughness=k.math('ADD', .28, k.math('MULTIPLY', us, .4)), i_Coat_Weight=.4, i_Coat_Roughness=.15, i_Normal=k.n('Bump', i_Strength=.25, i_Distance=.004, i_Height=n)))
    k = N("M_beton"); co = k.n('TexCoord').outputs["Object"]; t = tx(k, co, "concrete_wall_008", 2.4); k.fin(k.n('BsdfPrincipled', i_Base_Color=k.mix(1, t, k.rampe(k.bruit(co, 1.3, 6, .65), .3, .75, .25, .75), 'MULTIPLY'), i_Roughness=.62, i_Coat_Weight=.35, i_Coat_Roughness=.2, i_Normal=k.n('Bump', i_Strength=.4, i_Distance=.01, i_Height=tx(k, co, "concrete_wall_008", 2.4, "disp", True))))
    k = N("M_ondulee"); co = k.n('TexCoord').outputs["Object"]; k.fin(k.n('BsdfPrincipled', i_Base_Color=k.mix(k.rampe(k.bruit(co, 1.5, 7, .7), .45, .68), (.20, .215, .21, 1), (.055, .034, .022, 1)), i_Roughness=.5, i_Metallic=.15))
    k = N("M_brique"); co = k.n('TexCoord').outputs["Object"]; t = tx(k, co, "factory_brick", 1.9); m = k.n('Mapping'); k.met(m, 0, co); m.inputs[3].default_value = (2, 2, .4); k.fin(k.n('BsdfPrincipled', i_Base_Color=k.mix(1, t, k.rampe(k.bruit(m, 1.0, 6, .65), .32, .7, .95, .35), 'MULTIPLY'), i_Roughness=.6, i_Coat_Weight=.25, i_Coat_Roughness=.25, i_Normal=k.n('Bump', i_Strength=.8, i_Distance=.02, i_Height=tx(k, co, "factory_brick", 1.9, "disp", True))))
    return [bpy.data.materials[n] for n in ("M_charpente", "M_tigre", "M_beton", "M_ondulee", "M_brique")]
PAS = 1.55
def tablier(mats):
    A = Acc(); u0, u1 = -27.0, 9.0; X = np.arange(u0 + .35, u1, PAS); lig = lambda a, b, p=.115: np.arange(a, b, p)
    def poutre(w, u0, u1, z0, z1, riv=(-1,), semelle=.44):
        """ame, semelles, cornieres et rivets d'une poutre maitresse"""
        A.boite(u0, u1, w - .008, w + .008, z0, z1); 
        for z, sg in ((z0, -1), (z1, 1)): A.boite(u0, u1, w - semelle / 2, w + semelle / 2, *(sorted((z, z + sg * .022)))); A.boite(u0 + 1.5, u1 - 1.5, w - semelle / 2 + .03, w + semelle / 2 - .03, *(sorted((z + sg * .022, z + sg * .040))))
        for sg in (-1, 1):
            for z, up in ((z0, 1), (z1, -1)): A.corniere((u0, w + sg * .008, z), (u1, w + sg * .008, z), .10, .012, (0, sg, 0), (0, 0, up))
        q = lig(u0, u1)
        for sg in riv:
            for z in (z0 + .062, z1 - .062): A.rivets(np.c_[q, np.full(len(q), w + sg * .020), np.full(len(q), z)], (0, sg, 0))
        for dw in (-.155, -.085, .085, .155): A.rivets(np.c_[q, np.full(len(q), w + dw), np.full(len(q), z0 - .040)], (0, 0, -1))
    poutre(-1.15, u0, u1, 4.44, 5.74); poutre(3.9, u0, 20, 4.44, 5.50, (-1,)); poutre(8.9, u0, 20, 4.44, 5.50, (-1,))
    # consoles cintrees sous la passerelle, raidisseurs, recouvrements
    t = np.linspace(0, math.pi / 2, 11); cw, cz = -1.17 - .90 * (1 - np.cos(t)), 4.60 + 1.02 * np.sin(t)
    for x in X:
        for i in range(10): A.boite; V = [(x + d, cw[i + a], z) for d in (-.006, .006) for a, z in ((0, cz[i]), (1, cz[i + 1]), (1, 5.69), (0, 5.69))]; A.add(V, [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1)]); A.barre((x, cw[i], cz[i]), (x, cw[i + 1], cz[i + 1]), .13, .012, (0, -math.sin(t[i]) * .0 - 1, -.6 * math.sin(t[i])))
        for sg in (-1, 1): A.corniere((x + sg * .006, -1.158, 4.56), (x + sg * .006, -1.158, 5.70), .085, .011, (sg, 0, 0), (0, -1, 0)); q = lig(4.68, 5.66); A.rivets(np.c_[np.full(len(q), x + sg * .055), np.full(len(q), -1.170), q], (0, -1, 0)); q = lig(-1.98, -1.22, .12); A.rivets(np.c_[np.full(len(q), x + sg * .006), q, np.full(len(q), 5.62)], (sg, 0, 0))
        y = x + PAS / 2; A.boite(y - .006, y + .006, -1.27, -1.158, 4.555, 5.63); A.corniere((y + .006, -1.158, 4.56), (y + .006, -1.158, 5.63), .075, .010, (1, 0, 0), (0, -1, 0)); q = lig(4.68, 5.6); A.rivets(np.c_[np.full(len(q), y + .048), np.full(len(q), -1.168), q], (0, -1, 0))
    for x in np.arange(-21.4, 9, 6.2):
        A.boite(x - .26, x + .26, -1.176, -1.158, 4.56, 5.62); gx, gz = np.meshgrid(np.array([-.21, -.13, -.05, .05, .13, .21]) + x, lig(4.64, 5.58, .105)); A.rivets(np.c_[gx.ravel(), np.full(gx.size, -1.176), gz.ravel()], (0, -1, 0))
    # passerelle : longeron en U, platelage, boulons, chemin de cables
    A.boite(u0, u1, -2.11, -2.085, 5.62, 5.92); A.boite(u0, u1, -2.11, -2.00, 5.92, 5.94); A.boite(u0, u1, -2.11, -2.00, 5.60, 5.62); A.boite(u0, u1, -2.085, -1.0, 5.705, 5.72, 3)
    for x in X: A.rivets([(x + a, -2.11, z) for a in (-.05, .05) for z in (5.69, 5.77, 5.85)], (0, -1, 0), .016)
    for w, z, r in ((-1.30, 5.50, .034), (-1.30, 5.40, .022), (-1.42, 5.565, .018)):
        n = 8; V = [(u, w + r * math.cos(a), z + r * math.sin(a)) for u in (u0, u1) for a in np.arange(n) * 2 * math.pi / n]; A.add(V, [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], 3)
    # traverses, longerons sous les rails, contreventement, goussets
    for x in np.arange(u0 + .35, 20, PAS):
        A.boite(x - .006, x + .006, -1.14, 8.9, 5.0, 5.52); A.boite(x - .10, x + .10, -1.14, 8.9, 4.985, 5.0); A.boite(x - .10, x + .10, -1.14, 8.9, 5.52, 5.535)
        if x > -13 and x < 12:
            q = lig(-.9, 5.5, .16)
            for d in (-.06, .06): A.rivets(np.c_[np.full(len(q), x + d), q, np.full(len(q), 4.985)], (0, 0, -1), .014)
            q = lig(-1.0, 4.5, .16); A.rivets(np.c_[np.full(len(q), x - .006), q, np.full(len(q), 5.06)], (-1, 0, 0), .013)
    for w in (.4, 1.9, 2.7, 5.2, 6.7, 7.9): A.boite(u0, 20, w - .006, w + .006, 5.10, 5.56); A.boite(u0, 20, w - .08, w + .08, 5.085, 5.10)
    P = np.arange(u0 + .35, 20, PAS)
    for i in range(0, len(P) - 2, 2):
        for w0, w1 in ((-1.0, 3.8), (4.0, 8.8)):
            a, b = P[i], P[i + 2]; wm = (w0 + w1) / 2
            for p, q in (((a, w0), (b, wm)), ((b, w0), (a, wm)), ((a, wm), (b, w1)), ((b, wm), (a, w1))): A.barre((*p, 4.962), (*q, 4.962), .09, .010, (0, 0, 1)); A.barre((*p, 4.972), (*q, 4.972), .010, .075, (0, 0, 1))
            A.boite((a + b) / 2 - .17, (a + b) / 2 + .17, (w0 + wm) / 2 - .17, (w0 + wm) / 2 + .17, 4.952, 4.962)
    # bac acier nervure au-dessus
    pas = .22; n = int((20 - u0) / pas); prof = [(0, 5.60), (.09, 5.60), (.115, 5.65), (.195, 5.65)]; V = []; 
    for i in range(n): V += [(u0 + i * pas + a, w, z) for w in (-1.1, 9) for a, z in prof]
    F = []; 
    for i in range(n):
        for j in range(4):
            a = i * 8 + j; b = i * 8 + j + 1 if j < 3 else (i + 1) * 8; 
            if b < n * 8: F.append((a, b, b + 4, a + 4))
    A.add(V, F, 3); A.boite(u0, 20, -1.1, 9, 5.66, 5.78, 2)
    # bandes de gabarit jaunes et noires sur l'ame, entre les consoles
    for x in X:
        if -3.9 < x < 3.6:
            for a, b in ((x + .10, x + PAS / 2 - .03), (x + PAS / 2 + .10, x + PAS - .10)): A.boite(a, b, -1.196, -1.178, 4.585, 5.02, 1, lambda u, w, z: u + z)
    # descente d'eau pres du poteau de droite
    return A.objet("viaduc", mats, -64)
def poteau(A, x, y, h=4.40, base="rond", tigre=True):
    """poteau treillis : 4 cornieres, treillis croise rive, goussets, socle"""
    a, b, c, e = .25, .21, .09, .012; z0 = .10
    for i in (-1, 1):
        for j in (-1, 1): A.corniere((x + i * a, y + j * b, z0), (x + i * a, y + j * b, h), c, e, (0, -j, 0), (-i, 0, 0)); 
    def treillis(P, L, n, double):
        """P(l, z) -> point ; L = demi-largeur"""
        pas = 2 * L * 1.0; zs = np.arange(z0 + .55, h - .42 - pas, pas)
        for i, z in enumerate(zs):
            for sg in ((1, -1) if double else ((1,) if i % 2 else (-1,))): p, q = P(-L * sg, z), P(L * sg, z + pas); A.barre(p, q, .055, .010, n); A.rivets([np.array(p) + np.array(n) * .010, np.array(q) + np.array(n) * .010], n, .016)
            if double: A.rivets([np.array(P(0, z + pas / 2)) + np.array(n) * .012], n, .015)
        for za, zb in ((z0, z0 + .50), (h - .40, h)):
            p, q = P(0, za), P(0, zb); A.barre(p, q, 2 * L + .06, .012, n); A.rivets([np.array(P(l, z)) + np.array(n) * .012 for l in (-L + .02, L - .02) for z in np.arange(za + .06, zb, .10)], n, .015)
    for j in (-1, 1): treillis(lambda l, z, j=j: (x + l, y + j * b, z), a - .05, (0, j, 0), True)
    for i in (-1, 1): treillis(lambda l, z, i=i: (x + i * a, y + l, z), b - .05, (i, 0, 0), True)
    A.boite(x - .42, x + .42, y - .38, y + .38, h, h + .035); A.boite(x - .36, x + .36, y - .33, y + .33, .08, .11)
    if tigre:      # toles de protection rayees, a hauteur de vehicule
        for j in (-1, 1): A.boite(x - a - .02, x + a + .02, *sorted((y + j * (b + .016), y + j * (b + .028))), 1.0, 3.05, 1, lambda u, w, z: u + z)
        for i in (-1, 1): A.boite(*sorted((x + i * (a + .016), x + i * (a + .028))), y - b - .02, y + b + .02, 1.0, 3.05, 1, lambda u, w, z: w + z)
    if base == "rond":
        n = 40; R = .47; H = .84; T_ = np.arange(n + 1) * 2 * math.pi / n; pr = [(R, 0), (R, H - .05), (R - .015, H - .015), (R - .05, H)]; V, D = [], []
        for r, z in pr:
            for t in T_: V.append((x + r * math.cos(t), y + r * math.sin(t), z)); D.append(t * R * 1.0828 + z)     # 1.0828 : nombre entier de rayures sur le tour
        F = [(i * (n + 1) + j, i * (n + 1) + j + 1, (i + 1) * (n + 1) + j + 1, (i + 1) * (n + 1) + j) for i in range(3) for j in range(n)]; A.add(V, F, 1, D); A.add([(x + (R - .05) * math.cos(t), y + (R - .05) * math.sin(t), H) for t in T_[:-1]], [tuple(range(n))], 2)
    else: A.boite(x - .46, x + .46, y - .42, y + .42, 0, .10, 2)
def portique(A, x0, x1, y, h=4.40):
    """traverse en treillis entre deux poteaux, avec goussets en arc"""
    a, b = x0 + .25, x1 - .25
    for j in (-1, 1):
        n = (0, j, 0); Y = y + j * .16; A.corniere((a, Y, h - .02), (b, Y, h - .02), .085, .011, n, (0, 0, -1)); A.corniere((a, Y, 3.80), (b, Y, 3.80), .085, .011, n, (0, 0, 1)); q = np.arange(a + .06, b, .12); [A.rivets(np.c_[q, np.full(len(q), Y + j * .012), np.full(len(q), z)], n, .014) for z in (h - .06, 3.84)]
        m = max(1, round((b - a) / .50)); xs = np.linspace(a, b, m + 1)
        for i in range(m):
            for p, q in (((xs[i], 3.85), (xs[i + 1], h - .07)), ((xs[i], h - .07), (xs[i + 1], 3.85))): A.barre((p[0], Y, p[1]), (q[0], Y, q[1]), .05, .010, n)
            A.rivets([((xs[i] + xs[i + 1]) / 2, Y + j * .022, (3.85 + h - .07) / 2)], n, .018)
        t = np.linspace(0, math.pi / 2, 10)
        for X0, sg in ((a, 1), (b, -1)):
            r1, r2 = min(1.15, (b - a) / 2 - .05), 1.05; px, pz = X0 + sg * r1 * (1 - np.cos(t)), 3.80 - r2 + r2 * np.sin(t)
            for i in range(9): A.barre((px[i], Y - j * .08, pz[i]), (px[i + 1], Y - j * .08, pz[i + 1]), .16, .012, (sg * math.cos(t[i]) , 0, -math.sin(t[i]) - .001))
            for i in (2, 4, 6): A.barre((px[i], Y, pz[i]), (X0, Y, pz[i] + (px[i] - X0) * sg * .8), .045, .009, n); A.barre((px[i], Y, pz[i]), (px[i] + sg * .0, Y, 3.82), .045, .009, n)
    A.boite(a, b, y - .17, y + .17, h - .012, h)
def poteaux(mats):
    A = Acc(); g, d = [-4.12 + 5.05 * i for i in range(5)], [1.34 + 5.05 * i for i in range(4)]
    for i, x in enumerate(g): poteau(A, x, 3.5, base="rond" if i < 2 else "carre", tigre=i in (0, 1))
    for i, x in enumerate(d): poteau(A, x, -1.95, base="rond" if i < 1 else "carre", tigre=i < 1)
    for L, y in ((g, 3.5), (d, -1.95)): [portique(A, p, q, y) for p, q in zip(L, L[1:])]
    return A.objet("poteaux", mats, -28, O)
if __name__ == "__main__":
    import time; t = time.time(); bpy.ops.wm.read_factory_settings(use_empty=True); M = matieres(); a, b = tablier(M), poteaux(M); print("faces", len(a.data.polygons), len(b.data.polygons), round(time.time() - t, 1), "s"); s = scene(); cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); s.collection.objects.link(cam); s.camera = cam; cam.location = (-19.5, 5.2, 1.6); cam.rotation_euler = (rad(95), 0, rad(-106)); cam.data.lens = 35; bpy.ops.mesh.primitive_plane_add(size=200); s.render.engine = 'CYCLES'; bpy.ops.wm.save_as_mainfile(filepath=V_ + "essai.blend", compress=False)
