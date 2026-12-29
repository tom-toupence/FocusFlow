# Assemblage de la ville et rendu : python ville.py sortie [cle=valeur]   (l, ht, n, f, inc, h, exr=1, foule, seuil, zone, ...)
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sol import *; from rail import lisse; from immeuble import uv4, UVH, UVV, UVP; from plan import *; import plan, json, time, random
from mathutils import Matrix, Vector
if __name__ == "__main__":
    T0 = time.time(); out = sys.argv[1]; opt = dict(a.split("=", 1) for a in sys.argv[2:]); ICI = RACINE + "tokyo/"; bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; D = {}; R = random.Random(11)
    CAM = dict(pos=tuple(float(x) for x in opt.get("pos", "0,0,52").split(",")), f=float(opt.get("f", 24)), inc=float(opt.get("inc", 14)), lacet=float(opt.get("lacet", 0))); plan.CAM = CAM
    for l in "heros rue centre fond1 fond2 toits rail mob foule vehic im fond kobe site".split():
        with bpy.data.libraries.load(f"{ICI}lib_{l}.blend", link=False) as (a, b): b.objects = [x for x in a.objects if not (l == "im" and x == "b_noir_")]
        D.update({o.name: o for o in b.objects})
    if "Nuit" in bpy.data.node_groups:         # derniere version du groupe des interieurs, quelle que soit la date des bibliotheques
        V_ = [q for q in bpy.data.node_groups if q.name.split(".")[0] == "Nuit"]; [setattr(q, "name", f"vieux{i}") for i, q in enumerate(V_)]; N_ = groupe(); [q.user_remap(N_) for q in V_]
    print("charge", len(D), round(time.time() - T0, 1), flush=True); DIM = {}
    def dim(n):
        if n not in DIM: v = np.empty(len(D[n].data.vertices) * 3, np.float32); D[n].data.vertices.foreach_get("co", v); v = v.reshape(-1, 3); DIM[n] = (v.min(0), v.max(0))
        return DIM[n]
    M0 = Matrix.Translation((*A0, 0)) @ Matrix.Rotation(ANG, 4, 'Z'); COL = s.collection; GR = "fenetres magasin ens_angle ens_droite ens_avenue ens_gauche ens_loin ecr_angle ecr_autres rue_carrefour rue_gare rue_loin vehicules train balises ciel".split()
    [s.view_layers[0].lightgroups.add(name=g) for g in GR]; NB = {}; ao = s.view_layers[0].aovs.add(); ao.name, ao.type = "ordre", 'COLOR'
    for m_ in bpy.data.materials:              # passe "ordre" des enseignes : un tirage par panneau
        if m_.name.split(".")[0] in ("E_h", "E_v", "E_p", "B_led") and m_.node_tree: g_ = G(m_.node_tree); g_.lie(g_.n('OutputAOV', aov_name="ordre").inputs['Color'], g_.vec(X(g_, g_.n('NewGeometry').outputs['Random Per Island']), 0, 1))
    def calque(grp, M, n=""):
        """calque de lumiere precis, pour allumer la ville quartier par quartier"""
        x, y = M.translation.x, M.translation.y
        if grp == "rue": return "rue_loin" if y > 187 else "rue_gare" if x < -21 or y > 164 or n.startswith("quai") else "rue_carrefour"
        if grp == "ecrans": return "ecr_angle" if n.startswith("h1") else "ecr_autres"
        if grp == "enseignes": k = n.split("_e")[0]; return "ens_angle" if k == "h1" else "ens_droite" if k in ("c1", "c2", "c3", "b_hotel") else "ens_avenue" if k in ("r2", "r3", "r4", "r5") else "ens_gauche" if k in ("gare", "l1", "q1", "mail", "grandmag") else "ens_loin"
        return grp
    def pose(n, M, grp="", loc=True):
        q = bpy.data.objects.new(n, D[n].data); q.matrix_world = M0 @ M if loc else M; COL.objects.link(q)
        if grp: q.lightgroup = calque(grp, M, n)
        NB[grp] = NB.get(grp, 0) + 1; return q
    def TR(t, y, z=0, a=0, e=1): return Matrix.Translation((t, y, z)) @ Matrix.Rotation(math.radians(a), 4, 'Z') @ (Matrix.Scale(e, 4) if e != 1 else Matrix())
    LUM = {}
    def lampe(M, W, col, taille=(1, 1), typ='AREA', grp="rue", cone=None, dur=.3, n=""):
        k = (typ, round(W), tuple(col), tuple(taille), cone)
        if k not in LUM:
            l = bpy.data.lights.new("l", typ); l.energy = W; l.color = col
            if typ == 'AREA': l.shape = 'RECTANGLE'; l.size, l.size_y = taille
            if typ == 'SPOT': l.spot_size = math.radians(cone or 120); l.spot_blend = .6; l.shadow_soft_size = dur
            LUM[k] = l
        q = bpy.data.objects.new("l", LUM[k]); q.matrix_world = M0 @ M; q.visible_camera = False; q.lightgroup = calque(grp, M, n); COL.objects.link(q); NB["lampes"] = NB.get("lampes", 0) + 1
    LOIN = {}
    def loin(n):
        """copie du maillage dont les enseignes n'echantillonnent plus de lumiere (au loin)"""
        if n not in LOIN:
            me = D[n].data.copy()
            for i, m in enumerate(me.materials):
                k = m.name + "_loin"
                if k not in bpy.data.materials: c = m.copy(); c.name = k; c.cycles.emission_sampling = 'NONE'
                me.materials[i] = bpy.data.materials[k]
            LOIN[n] = me
        return LOIN[n]
    TOURS = ["r_haut1", "r_haut3", "r_haut4", "r_haut5", "r_haut6", "b_tour", "r_haut2"]; ECR = {}; [ECR.setdefault(o["parent"], []).append(n) for n, o in D.items() if "parent" in o]
    def immeuble(n, t, y, a=0, prox=None):
        """pose un immeuble avec enseignes, ecrans, equipements de toit et lampes de vitrine"""
        if n in TOURS and proj(t, y, float(dim(n)[1][2]), CAM)[1] < 45: return
        M = TR(t, y, 0, a); d = proj(t, y, 0, CAM)[2]; prox = d < 330 if prox is None else prox; pose(n, M, "fenetres")
        if n + "_e" in D: q = pose(n + "_e", M, "enseignes"); q.data = q.data if d < 300 else loin(n + "_e")
        for e in ECR.get(n, []): pose(e, M, "ecrans")
        for x in json.loads(D[n].get("annexes", "[]")):
            if x[0] == "prop" and x[1] in D and d < 420: pose(x[1], M @ Matrix.Translation(x[2:5]) @ Matrix.Rotation(math.radians(x[5]), 4, 'Z'))
            if x[0] == "lampe" and prox and x[4] > 30: lampe(M @ Matrix.Translation(x[1:4]) @ Matrix.Rotation(math.radians(x[7]), 4, 'Z') @ Matrix.Rotation(math.radians(-25), 4, 'Y'), x[4] * float(opt.get("vitrine", 1)), x[5], x[6], grp="enseignes", n=n)
    # ------------------------------------------------ sol
    ASP = asphalte(); PAV = pave("S_pave", "concrete_pavers", (.62, .62, .64), 2.2); PAV2 = pave("S_dalle", "patterned_concrete_pavers", (.60, .57, .54), 2.6); BOR = uni("S_bordure", (.30, .30, .30), .35)
    BL, JA, RG, TA, BLE = peinture("P_blanc", (.78, .79, .78)), peinture("P_jaune", (.78, .50, .05)), peinture("P_rouge", (.58, .085, .035), .55, .27), peinture("P_tactile", (.80, .55, .04), .25), peinture("P_bleu", (.05, .16, .42))
    def soude(o): o.matrix_world = M0 @ o.matrix_world; return o
    g_ = Marq(); g_.q((-1500, -120, 0), (1500, -120, 0), (1500, 3000, 0), (-1500, 3000, 0), 0); soude(g_.objet("chaussee", [ASP]))
    TROT = [("tr_d1", rond(11, 57, 400, 163.5, (6, 0, 0, 2))), ("tr_d0", rond(11, -110, 400, 35, (0, 0, 0, 6))), ("tr_g1", rond(-19, -8, -11, 163.5, (3, 3, 2, 2))), ("tr_d2", rond(11, 187.5, 14, 192, (0, 0, 0, 0))), ("tr_q1", rond(9, 200, 60, 235, (5, 0, 0, 3))), ("tr_l1", rond(-140, 233, -11, 272, (0, 5, 3, 0))), ("gare", rond(-230, 134, -19, 163.5))]
    [soude(dalle(n, p, .15, [PAV if i % 2 else PAV2, BOR])) for i, (n, p) in enumerate(TROT)]
    m = Marq()
    # avenue : axe, files, voie de bus rouge, fleches, lignes d'arret
    for a, b in ((-110, 25.5), (68.5, 163), (190, 196), (238, 420)): m.ligne((-.12, a), (-.12, b), .13, 0); m.ligne((.12, a), (.12, b), .13, 0); [m.ligne((x, a), (x, b), .14, 0, 5, 5) for x in (-7.4, -3.7, 3.7, 7.4)]; [m.ligne((x, a), (x, b), .13, 0) for x in (-10.7, 10.7)]
    m.r(7.5, 68.2, 11, 164, 2, .006); m.r(7.5, -110, 11, 24.2, 2, .006)
    for i in range(12):                    # la voie rouge tourne au coin du trottoir
        a0, a1 = [math.radians(180 - 90 * (i + j) / 12) for j in (0, 1)]; m.q(*[(17 + q * math.cos(u), 29 + q * math.sin(u), .006) for q, u in ((6.02, a0), (9.5, a0), (9.5, a1), (6.02, a1))][::-1], 2)
    m.r(17, 35.02, 90, 38.5, 2, .006); m.r(7.5, 24.2, 11, 29, 2, .006); m.r(0.3, 67.2, 10.7, 67.65, 0); m.r(-10.7, 24.3, -.3, 24.75, 0)
    m.zebra((-10.6, 62.3), (10.6, 62.3), 7.4); m.zebra((-10.6, 29.8), (10.6, 29.8), 7.4); m.zebra((16.4, 56.6), (16.4, 35.4), 7.2); m.diagonale((-9.4, 37.6), (9.4, 54.6), 5.6); m.diagonale((-9.4, 54.6), (9.4, 37.6), 5.6, z=.014)
    for x in (24., 46., 68., 90., 112.): [m.ligne((x, y), (x + 14, y), .14, 0, 5, 5) for y in (39., 42.6, 49.6, 53.2)]
    m.ligne((21.6, 45.9), (300, 45.9), .15, 0); m.ligne((21.6, 46.2), (300, 46.2), .15, 0); m.r(21.4, 46.4, 21.85, 56.6, 0); [m.ligne((22, y), (300, y), .13, 0) for y in (35.4, 56.6)]
    for x, tr in ((1.9, 1), (5.5, 0), (9.1, 0)): [m.fleche(x, y, -math.pi / 2, tr if y < 85 else 0) for y in (82, 112, 140)]
    for x in (-1.9, -5.5, -9.1): [m.fleche(x, y, math.pi / 2, 0) for y in (74, 104, 134)]
    for y in (41, 44.3): m.fleche(30, y, 0)
    for y in (47.8, 51.4, 54.8): m.fleche(33, y, math.pi)
    # bandes podotactiles
    for x in (12.4, -12.4): m.ligne((x, 68 if x > 0 else -6), (x, 163), .32, 3, z=.158)
    m.ligne((12.4, 58.6), (12.4, 66.5), .6, 3, z=.158); m.ligne((-12.4, 26), (-12.4, 34), .6, 3, z=.158); m.ligne((-12.4, 58.6), (-12.4, 66.5), .6, 3, z=.158); m.ligne((13, 58.3), (21, 58.3), .6, 3, z=.158); m.ligne((21, 60), (300, 60), .32, 3, z=.158)
    # gare routiere : ilots, voies, zebras jaunes
    ILOTS = [(-28.5, 24, 100), (-46.5, 38, 98)]; ILH = [(54, -124, -80), (74, -130, -78), (94, -128, -76)]
    for i, (x, a, b) in enumerate(ILOTS): soude(dalle(f"il{i}", rond(x - 1.9, a, x + 1.9, b, (1.9,) * 4), .15, [PAV, BOR])); [m.ligne((x + k, a + 2), (x + k, b - 2), .3, 3, z=.158) for k in (-1.35, 1.35)]; [m.ligne((x + k * 5.4, a), (x + k * 5.4, b), .14, 0) for k in (-1, 1)]; [m.ligne((x + k * 2.1, a), (x + k * 5.4, a), .14, 0) for k in (-1, 1)]
    for i, (y, a, b) in enumerate(ILH): soude(dalle(f"ih{i}", rond(a, y - 1.8, b, y + 1.8, (1.8,) * 4), .15, [PAV, BOR])); [m.ligne((a + 2, y + k), (b - 2, y + k), .3, 3, z=.158) for k in (-1.25, 1.25)]; [m.ligne((a, y + k * 5.3), (b, y + k * 5.3), .14, 0) for k in (-1, 1)]
    for x, a, b in ILOTS:
        for y0, s_ in ((a - 8, 1), (b + 1, 1)): [m.ligne((x - 3 + k * .9, y0), (x - 3 + k * .9 + 3, y0 + 5.5), .2, 1) for k in range(5)]
    for x in (-37.4,): [m.fleche(x, y, math.pi / 2, 0) for y in (30, 64)]
    m.ligne((-55, 22), (-55, 108), .16, 1);
    TX_ = [(-59.6 - i * 3.3, 34, 100) for i in range(3)]         # station de taxis : files et ilot plante
    for x, a, b in TX_ + [(-59.6 - 9.9, 34, 100)]: m.ligne((x + 1.65, a), (x + 1.65, b), .12, 0)
    for y in np.arange(36, 100, 5.6): [m.ligne((x - 1.6, y), (x + 1.6, y), .10, 0) for x, _, _ in TX_]
    m.r(-70.3, 101, -57.6, 101.4, 0)
    m.ligne((-70, 108), (-22, 108), .16, 0, 3, 2); m.ligne((-70, 118), (-22, 118), .16, 0, 3, 2); [m.fleche(x, 113, math.pi, 0) for x in (-30, -56)]
    m.zebra((-22, 113), (-22 - .01, 131), 5)
    # au-dela du viaduc : deuxieme carrefour, rue pietonne
    m.zebra((-10, 198), (10, 198), 5); m.zebra((-10, 230), (8, 230), 5); m.diagonale((-9, 203), (8, 226), 4.5); m.diagonale((-9, 226), (8, 203), 4.5, z=.014); m.zebra((-13, 203), (-13, 226), 5)
    soude(m.objet("marquage", [BL, JA, RG, TA, BLE]))
    PO = RACINE + "assets/polices/ttf/noto-sans-jp-700-japanese.ttf"
    for i, (tx, x, y, a) in enumerate((("バス専用", 9.1, 96, -90), ("バス専用", 9.1, 126, -90), ("バス専用", 9.1, 152, -90), ("止まれ", -40, 113, 180), ("バスのりば", -37.4, 84, 90))):
        for k, c in enumerate(tx): d = math.radians(a); soude(texte(f"tx{i}{k}", c, x - math.cos(d) * -(len(tx) / 2 - k - .5) * 3.0 * (1 if True else -1), y + math.sin(d) * (len(tx) / 2 - k - .5) * 3.0, d, 1.9, 1.35, BL, PO))
    # ------------------------------------------------ immeubles du premier rang
    for n, t, y, a in (("h1", 18, 66, 0), ("c1", 44.6, 66, 0), ("b_hotel", 85.6, 83, 0), ("c3", 102.5, 66, 0), ("c2", 70, 101, 0), ("r2", 18, 89, 0), ("r3", 18, 100.6, 0), ("r4", 18, 117.2, 0), ("r5", 18, 133, 0), ("q1", 20, 202, 0), ("l1", -62, 238, 0), ("mail", 15, 242, 0), ("tour_or", -168, 520, 24), ("t1", 14, 281, 0), ("t3", 14, 294.6, 0), ("t2", 14, 310.2, 0), ("t4", 14, 321.8, 0), ("t5", 14, 334.4, 0), ("t6", 14, 351, 0), ("t4", 14, 373.6, 0), ("t3", 14, 386.2, 0), ("t5", 14, 401.8, 0)): immeuble(n, t, y, a)
    pose("grandmag", TR(-101, 224, 0, 0), "magasin"); immeuble("gare", -131, 137.5)
    lt = lisse("L_lettres", (1, .62, .14), 2.6); lt2 = uni("B_caisson", (.05, .05, .055), .4, .5, .2)          # grandes lettres sur le toit du grand magasin
    for i, c_ in enumerate("夜空百貨店"):
        q = bpy.data.curves.new("lt", 'FONT'); q.body = c_; q.font = bpy.data.fonts.load(RACINE + "assets/polices/ttf/noto-sans-jp-900-japanese.ttf", check_existing=True); q.size = 7.2; q.extrude = .25; q.align_x = 'CENTER'; q.resolution_u = 2; o = bpy.data.objects.new("lt", q); COL.objects.link(o); o.data.materials.append(lt); o.matrix_world = M0 @ TR(-117 + i * 8.0, 205, 41.5) @ Matrix.Rotation(math.radians(90), 4, 'X'); o.lightgroup = "ens_gauche"
    # ------------------------------------------------ remplissage : rangees dos a dos, rues etroites
    BIB = [f"f{i:02d}" for i in range(22)]; GROS = ["b_ruban", "b_pierre", "b_hotel", "b_noir", "b_blocs", "b_courbe", "b_bandes", "r_briques", "r_carre", "r_balcons"]; OCC = [(13, 279, 39, 421), (14, 238, 62, 278), (-178, 505, -140, 548), (18, 60, 140, 100), (18, 60, 45, 163), (-62, 190, -20, 266), (-136, 190, -66, 258), (18, 200, 52, 232), (-13, 230, 13, 430), (-240, 128, -19, 190), (-400, 163, 400, 189)]
    def libre(b): return not any(b[0] < o[2] and b[2] > o[0] and b[1] < o[3] and b[3] > o[1] for o in OCC)
    def rangee(y, x0, x1, bib, sens=0, hmax=99, saut=.10):
        x = x0
        while x < x1:
            if R.random() < saut: x += R.uniform(4, 7); continue
            n = R.choice(bib); a = R.choice((0, 0, 0, 90, -90)) + sens; lo, hi = dim(n); c, i = math.cos(math.radians(a)), math.sin(math.radians(a)); P_ = [(p * c - q * i, p * i + q * c) for p in (lo[0], hi[0]) for q in (lo[1], hi[1])]; mx, my, Mx, My = min(p[0] for p in P_), min(p[1] for p in P_), max(p[0] for p in P_), max(p[1] for p in P_); w, d = Mx - mx, My - my; b = (x, y, x + w, y + d)
            if hi[2] > hmax: continue
            if libre(b) and visible(x + w / 2, y, hi[2], 260, CAM): immeuble(n, x - mx, y - my, a); OCC.append((b[0] + .4, b[1] + .4, b[2] - .4, b[3] - .4))
            x += w + R.choice((.5, .8, 1.2, 1.2, 4.5))
    for y in (93, 117, 141): rangee(y, 46, 260, BIB + GROS[:3], hmax=44)
    for y in (191, 213, 237, 262, 288, 314, 340, 368): rangee(y + R.uniform(-2, 2), 14 if y > 235 else 54, 460, BIB + GROS)
    for y in (268, 292, 316, 342, 368): rangee(y + R.uniform(-2, 2), -330, -14, BIB + GROS)
    for y in (100, 120, 192, 216, 240): rangee(y, -330, -142, BIB + GROS)
    for y in range(396, 640, 34): rangee(y + R.uniform(-3, 3), -520, 620, BIB + GROS * 2 + (TOURS[:5] if y > 430 else []), saut=.14)
    for n, t, y, a in (("r_haut1", 60, 640, 20), ("r_haut4", 330, 700, 30), ("r_haut3", -190, 760, 10), ("r_haut6", 470, 620, 0), ("r_haut5", -420, 820, 45), ("r_haut2", 700, 900, 10), ("r_haut1", 190, 880, 60), ("r_haut6", -60, 900, 15), ("b_tour", 420, 980, 0), ("r_haut4", -560, 700, 0), ("r_haut3", 560, 780, 40)): immeuble(n, t, y, a)
    # ------------------------------------------------ lointain : quartier reel et tours
    for x, y, a in ((-560, 900, 20), (120, 960, 110), (760, 900, 200), (-1150, 1250, 70), (420, 1500, 300), (-420, 1500, 160), (1250, 1300, 10), (860, 560, 290), (-900, 520, 130), (1500, 900, 80)): pose("plateau", TR(x, y, -8, a), "fenetres")
    for n, x, y, a, e in (("sky_a", -300, 1500, 0, 2.2), ("sky_a", 700, 1700, 90, 2.4), ("sky_b", 350, 2300, 10, 1.), ("sky_b", -900, 2400, 0, .8)): pose(n, TR(x, y, 0, a, e), "fenetres")
    # ------------------------------------------------ viaduc, quais, trains
    pose("viaduc", TR(0, 0)); pose("quai1", TR(0, 0)); pose("quai1_e", TR(0, 0), "rue")
    for y, z, x0, sens, nb in ((167.9, 7.67, -150, 1, 10), (183.1, 7.67, 40, -1, 10)):
        for i in range(nb): pose("train_a" if (i == nb - 1 if sens > 0 else i == 0) and sens > 0 else "train_a" if i == 0 and sens < 0 else "train_z" if (i == 0 and sens > 0) or (i == nb - 1 and sens < 0) else "train_m", TR(x0 + sens * i * 19.9, y, z, 0 if sens > 0 else 180), "train")
    for x in np.arange(-210, -30, 15): lampe(TR(float(x), 175.5, 12.1), 90, (.93, .97, 1), (13, 4), grp="rue")
    for x in np.arange(-228, -134, 14): lampe(TR(float(x), 163.6, 6.2, -90) @ Matrix.Rotation(math.radians(-40), 4, 'Y'), 260, (1, .80, .52), (3, .4), grp="rue")
    # ------------------------------------------------ mobilier et eclairage public
    LC = (1, .86, .66); LG = (.66, 1, .82); LT = (1, .72, .42)
    def lampad(t, y, a=90, n="lamp2", W=float(opt.get("lamp", 1000)), col=None):
        pose(n, TR(t, y, .15, a), "rue"); c, i = math.cos(math.radians(a)), math.sin(math.radians(a)); h = 9.6 if n == "lamp2" else 8.1
        for k in ((1, -1) if n == "lamp2" else (1,)): lampe(TR(t + c * 2.2 * k, y + i * 2.2 * k, h), W, col or LC, typ='SPOT', cone=140, dur=.25)
    for y in (76, 100, 124, 148): lampad(11.8, y, 0); lampad(-11.8, y + 6, 0)
    for y in (4, 26): lampad(-11.8, y, 0)
    for x, y in ((12.6, 58), (12.2, 33.6), (-12.4, 46), (21, 58.6)): lampad(x, y, 45, W=float(opt.get("lamp", 1000)) * 1.5)
    for x in (36, 62, 88, 114): lampad(x, 57.8)
    for y in (196, 228, 256, 284, 312, 345, 380): lampad(-10, y, 0, "lamp1", 3200, LT); lampad(10, y + 8, 180, "lamp1", 3200, LT)
    for x, y in ((-36.5, 22), (-53.5, 30), (-36.5, 104), (-53.5, 104), (-75.6, 46), (-75.6, 88), (-104, 64), (-104, 84), (-24, 126)): pose("mat", TR(x, y), "rue"); [lampe(TR(x + math.cos(a_) * 1.2, y + math.sin(a_) * 1.2, 15.4, math.degrees(a_)) @ Matrix.Rotation(math.radians(-32), 4, 'Y'), float(opt.get("mat", 1500)), LG, typ='SPOT', cone=110, dur=.3) for a_ in (.6, 2.7, 4.8)]
    for x, a, b in ILOTS: [pose("auvent18", TR(x, y, .15, 90), "rue") for y in np.arange(a + 3, b - 18, 20.5)]
    for y, a, b in ILH: [pose("auvent18", TR(x, y, .15, 0), "rue") for x in np.arange(a + 3, b - 17, 20.5)]
    pose("auvent30", TR(-15.5, 74, .15, 90), "rue"); pose("auvent30", TR(-15.5, 108, .15, 90), "rue")
    for t, y, a, n in ((11.6, 67.6, 180, "feu_r"), (-11.6, 24, 0, "feu_r"), (20.6, 57.6, -90, "feu_r"), (-11.6, 67.6, 0, "feu_r"), (11.6, 24.6, 180, "feu_r"), (-10.4, 194, 0, "feu_v"), (9.6, 232, 180, "feu_v")): pose(n, TR(t, y, .15, a if n != "x" else 0), "rue")
    for y in list(np.arange(70, 160, 12.2)): pose("barr", TR(11.25, y, .15, 90)); pose("barr", TR(-11.25, y - 60 if y < 88 else y, .15, 90))
    for x in np.arange(24, 130, 12.2): pose("barr", TR(x, 57.3, .15, 0))
    for x in (30, 56, 82): lampad(x, 34.2)
    for x in np.arange(24, 100, 12.2): pose("barr", TR(x, 34.7, .15, 0))
    for y in np.arange(-20, 20, 12.2): pose("barr", TR(11.25, y, .15, 90)); 
    for y in (-4, 20): lampad(11.8, y, 0)
    for y in np.arange(20, 128, 12.2): pose("barr", TR(-18.7, y, .15, 90))
    # ------------------------------------------------ chantier, arbres, lumieres des rues au loin
    CH = (-128, 104, -72, 132)
    for x in np.arange(CH[0], CH[2] - 11, 12): pose("palissade", TR(float(x), CH[1], .02, R.uniform(-1, 1)))
    for y in np.arange(CH[1], CH[3] - 11, 12): pose("palissade", TR(CH[2], float(y), .02, 90)); pose("palissade", TR(CH[0], float(y), .02, 90))
    pose("bureaux", TR(-112, 126, 0, 0)); pose("bureaux", TR(-88, 127, 0, 0)); pose("pelle", TR(-96, 113, 0, 35)); pose("pelle", TR(-116, 112, 0, 160)); pose("conteneur", TR(-80, 112, 0, 80)); pose("conteneur", TR(-83.5, 113, 0, 85)); pose("camion07", TR(-104, 119, 0, 10))
    for x, y in ((-90, 109), (-108, 122), (-120, 118)): lampe(TR(x, y, 8.5), 6500, (.66, 1, .78), typ='SPOT', cone=130, dur=.3)
    for _ in range(26): pose("cone", TR(R.uniform(-126, -74), R.uniform(106, 122), 0, R.uniform(0, 360)))
    for i in range(18): pose("b_foule", TR(-70 + i * 2.35, 107.4, .0, 0)); pose("b_beton", TR(-75.2, 36 + i * 3.1, 0, 90))
    for i in range(9): pose("cone", TR(-23 - i * 3.2, 119.6, 0, 0))
    for i, y in enumerate(np.arange(240, 420, 11.5)): x = (-8, 8)[i % 2]; pose("zelkova", TR(x, float(y) + R.uniform(-2, 2), .1, R.uniform(0, 360), R.uniform(.62, .85))); lampe(TR(x * .82, float(y), 1.2) @ Matrix.Rotation(math.pi, 4, 'X'), 500, (1, .82, .42), typ='SPOT', cone=120, dur=.2)
    for x, y in ((-24, 236), (-34, 236), (-46, 235), (-58, 235), (-30, 191), (-44, 191), (-60, 191), (-76, 191)): pose("zelkova", TR(x, y, .1, R.uniform(0, 360), R.uniform(.7, 1)))
    for x in np.arange(-34, -200, -12): pose("ginkgo", TR(float(x), 133.2, .1, R.uniform(0, 360), R.uniform(.8, 1.05)))
    for y in np.arange(80, 162, 13.5): pose("ginkgo", TR(12.6, float(y), .1, R.uniform(0, 360), R.uniform(.7, .9)))
    for _ in range(90):
        x, y = R.uniform(-420, 440), R.uniform(200, 620)
        if visible(x, y, 10, 60, CAM): lampe(TR(x, y, 9), 2600, R.choice(((1, .78, .5), (1, .9, .74), (.85, .94, 1), (1, .62, .32))), typ='SPOT', cone=160, dur=.4)
    # ------------------------------------------------ place du premier plan : jardinieres plantees, bouche de metro
    for x, y, e_ in ((19.5, 28.5, .72), (28, 24, .85), (36.5, 29.5, .78), (45, 24.5, .9), (54, 29, .8), (64, 25, .85), (74, 29, .8)): pose("bac", TR(x, y, .15, 0), "rue"); pose("zelkova", TR(x, y, .5, R.uniform(0, 360), e_)); lampe(TR(x + 1.1, y - .6, .75) @ Matrix.Rotation(math.pi, 4, 'X'), 70, (1, .80, .46), typ='SPOT', cone=95, dur=.12); lampe(TR(x - 1.1, y + .7, .75) @ Matrix.Rotation(math.pi, 4, 'X'), 70, (1, .80, .46), typ='SPOT', cone=95, dur=.12)
    pose("metro", TR(24, 15.5, .15, 0), "rue"); lampe(TR(28, 13.8, 2.55), 120, (.93, .97, 1), (7, 1.6)); lampe(TR(22, 13.8, 2.4), 60, (.80, .90, 1), (.4, 2.4))
    pose("metro", TR(52, 14, .15, 0), "rue"); lampe(TR(56, 12.3, 2.55), 120, (.93, .97, 1), (7, 1.6))
    for x in (17, 33, 49, 65): lampad(x, 8.5, 30, "lamp1", 900)
    # ------------------------------------------------ vehicules
    AUT = [n for n in D if D[n].get("genre") == "auto"] + ["taxi_noir", "taxi_noir", "taxi_noir", "taxi_jaune", "taxi_bleu"]; CAMI = [n for n in D if D[n].get("genre") == "camion"]; BUS = [n for n in D if n.startswith("bus_")]
    def veh(n, t, y, a, W=float(opt.get("phare", 60))):
        L = dim(n)[1][0]; pose(n, TR(t, y, .01, a), "vehicules"); M = TR(t, y, 0, a) @ Matrix.Translation((L + .05, 0, .72)) @ Matrix.Rotation(math.radians(-86 + 0), 4, 'Y'); lampe(M, W, (1, .95, .86), typ='SPOT', cone=62, grp="vehicules", dur=.35)
    def file(x, y0, y1, a, pas, p=1., pb=.06):
        y = y0; sg = 1 if y1 > y0 else -1
        while (y1 - y) * sg > 0:
            n = R.choice(AUT) if R.random() > .16 else R.choice(CAMI)
            if R.random() < p: veh(n, x + R.uniform(-.25, .25), y, a + R.uniform(-1.2, 1.2))
            y += sg * (R.uniform(*pas) + (2.5 if n in CAMI else 0))
    file(1.9, 71, 162, -90, (7, 9.5)); file(5.5, 71.5, 162, -90, (7, 11), .9); file(-1.9, 74, 162, 90, (9, 17), .8); file(-5.5, 78, 162, 90, (9, 18), .75); file(-1.9, 21, -20, 90, (7, 10)); file(-5.5, 20.5, -20, 90, (7, 10)); file(-9.1, 84, 160, 90, (14, 30), .6)
    for x_, y_, a_ in ((25, 47.9, 180), (33, 48., 180), (42, 48., 180), (25.5, 51.5, 180), (34, 51.4, 180), (27, 54.9, 180), (38, 55, 180), (52, 40.7, 0), (66, 44.2, 0), (60, 51.3, 180), (78, 48, 180)): veh(R.choice(AUT + CAMI[:1]), x_, y_, a_)
    veh("bus_orange", 9.1, 141, -90, 90)
    for i, (x, a, b) in enumerate(ILOTS):
        for k, sens in ((-1, 90), (1, 90)):
            y = a + 9 + R.uniform(0, 5)
            while y < b - 5:
                if R.random() < .46: veh(R.choice(BUS), x + k * 3.45, y, sens + R.uniform(-1, 1), 90 if R.random() < .5 else 1)
                y += R.uniform(12.5, 16)
    for y, a, b in ILH:
        for k in (-1, 1):
            x = a + 8 + R.uniform(0, 4)
            while x < b - 4:
                if R.random() < .42: veh(R.choice(BUS), x, y + k * 3.4, 0 if k > 0 else 180, 1)
                x += R.uniform(12.5, 15)
    TAXI = ["taxi_noir"] * 6 + ["taxi_bleu", "taxi_jaune"]; ATT = [n.replace("taxi", "attente") for n in TAXI]
    for x, a, b in TX_:
        y = b - 3
        while y > a + 4: R.random() < .62 and (veh(R.choice(TAXI), x + R.uniform(-.12, .12), y, 90 + R.uniform(-1.5, 1.5), 40) if y > 92 or R.random() < .12 else pose(R.choice(ATT), TR(x + R.uniform(-.12, .12), y, .01, 90 + R.uniform(-1.5, 1.5)), "vehicules")); y -= 5.6
    for x_, y_, a_ in ((-63, 107, 40), (-49, 115.5, 176), (-26, 110.5, 182), (-12.9 - 6.6, 60, 90)): veh(R.choice(TAXI), x_, y_, a_)
    veh("bus_bleu", -40, 112, 176, 90); veh("bus_vert", -40.6, 56, 92, 90); veh("bus_rouge", -20.8, 40, 92, 90)
    for y in (205, 215): veh(R.choice(AUT), 28, y - 6, 180)
    file(1.9, 192, 197, -90, (8, 9)); file(-60, 194, 197, 0, (8, 9))
    # ------------------------------------------------ foule
    PAS = [f"passant{i:02d}" for i in range(90)]; NF = float(opt.get("foule", 1))
    def gens(n, x0, y0, x1, y1, z=.15, dirs=None, serre=0):
        for _ in range(int(n * NF)):
            a = R.uniform(0, 360) if dirs is None else R.choice(dirs) + R.gauss(0, 14); pose(R.choice(PAS), TR(R.uniform(x0, x1), R.uniform(y0, y1), z, a))
    for n in PAS:
        for i, q in enumerate(D[n].data.materials):
            if q and q.name.startswith("P_toile") and q.name[7] != "0" and R.random() < .55: D[n].data.materials[i] = bpy.data.materials["P_toile0" if R.random() < .5 else "P_vinyle"]
    AV_ = (0, 180); CR = (90, -90)
    gens(150, 12.8, 58.5, 17.6, 163, dirs=AV_); gens(95, 11.4, 58, 20, 66, ); gens(120, -18, 56, -12.6, 160, dirs=AV_); gens(120, -18, 22, -11.6, 60); gens(150, 20, 58.2, 128, 65.6, dirs=CR); gens(85, 11.6, 25, 18, 34.4); gens(60, 12, -20, 17, 25, dirs=AV_); gens(75, 21, 31.6, 90, 34.4, dirs=CR); gens(110, 18, 4, 80, 21); gens(34, 14, 12, 23.4, 16, dirs=CR)
    for i in range(int(190 * NF)):             # traversee en cours
        k = R.random()
        if k < .30: x, y, a = R.uniform(-10.5, 10.5), R.gauss(62.3, 1.9), R.choice(CR)
        elif k < .52: x, y, a = R.uniform(-10.5, 10.5), R.gauss(29.8, 1.9), R.choice(CR)
        elif k < .70: x, y, a = R.gauss(16.4, 1.8), R.uniform(36, 56), R.choice(AV_)
        else: u = R.random(); q = R.random() < .5; x, y, a = -9.8 + 19.6 * u + R.gauss(0, 1.3), (37.2 + 17.8 * u if q else 55 - 17.8 * u) + R.gauss(0, 1.3), R.choice((-48, 132) if q else (-132, 48))
        pose(R.choice(PAS), TR(x, y, .01, a + R.gauss(0, 12)))
    for x, a, b in ILOTS: gens(42, x - 1.5, a + 3, x + 1.5, b - 3)
    for y, a, b in ILH: gens(26, a + 3, y - 1.4, b - 3, y + 1.4)
    gens(90, -150, 135, -22, 142); gens(150, -9, 198, 8, 230, .01); gens(460, -9, 234, 9, 420, .01, AV_); gens(60, -60, 234, -13, 237); gens(60, 12, 200, 19, 234)
    for x in (18, 30, 42, 54): lampe(TR(x, 230, 35) @ Matrix.Rotation(math.radians(118), 4, 'X'), 5200, (1, .93, .82), (5, .6), grp="rue")          # projecteurs du grand mur clair
    BA = bpy.data.meshes.new("balise"); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1); bm.to_mesh(BA); bm.free(); BA.materials.append(lisse("L_balise", (1, .03, .02), 26)); BA.materials[0].cycles.emission_sampling = 'NONE'; NBAL = 0      # feux rouges d'aviation au sommet des tours
    for o in [q for q in COL.objects if q.type == 'MESH' and q.data.name.split(".")[0] in {n for n in TOURS} | {"tour_or", "b_noir"}]:
        n = o.data.name.split(".")[0]; lo, hi = dim(n) if n in D else (None, None)
        if lo is None or hi[2] < 45: continue
        c_ = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get("co", c_); c_ = c_.reshape(-1, 3); c_ = c_[c_[:, 2] > hi[2] - 2.5]
        for ax, sg in ((0, 1), (0, -1), (1, -1)):
            x, y, z_ = c_[np.argmax(c_[:, ax] * sg)]; p = o.matrix_world @ Vector((float(x), float(y), float(z_) + .5)); d_ = (p - Vector(CAM["pos"])).length; q = bpy.data.objects.new("balise", BA); q.matrix_world = Matrix.Translation(p) @ Matrix.Scale(max(.3, d_ / 1900), 4); COL.objects.link(q); q.lightgroup = "balises"; NBAL += 1
    print("balises", NBAL)
    # ------------------------------------------------ enseignes de toit au second plan : au bord des vrais toits, alignees sur la facade que voit la camera
    bpy.context.view_layer.update(); DG = bpy.context.evaluated_depsgraph_get(); CP = Vector(CAM["pos"]); BAS = Vector((0, 0, -1)); E_ = Maille(); RT = random.Random(int(opt.get("toits", 8))); VUS = []; i_, l_ = math.radians(CAM["inc"]), math.radians(CAM["lacet"]); AV = Vector((-math.sin(l_) * math.cos(i_), math.cos(l_) * math.cos(i_), -math.sin(i_))); DR = Vector((math.cos(l_), math.sin(l_), 0)); HA = DR.cross(AV); f_ = CAM["f"] / 36 * 1920
    for _ in range(9000):
        if len(VUS) >= 28: break
        px, py = RT.uniform(5, 1915), RT.uniform(150, 335); u_, h, at = RT.choice(((1.25, 6.5, 2), (1.25, 8.5, 2), (1.25, 5, 2), (6.4, 1.9, 0), (6.4, 1.5, 0), (.157, 9, 1))); w = u_ * h; k, g_ = RT.randrange(80), RT.choice((.7, 1, 1.2))
        ok, p, n, *_z = s.ray_cast(DG, CP, (AV + DR * ((px - 960) / f_) + HA * ((540 - py) / f_)).normalized())
        if not ok or abs(n.z) > .2 or not 430 < (p - CP).length < 1200: continue
        N_ = Vector((n.x, n.y, 0)).normalized(); T_ = Vector((-N_.y, N_.x, 0)); ok, q, nq, *_z = s.ray_cast(DG, Vector((*(p - N_ * 1.3).to_2d(), 400)), BAS)
        if not ok or nq.z < .95 or not 13 < q.z < 90 or q.z < p.z - .5 or (CP - q).normalized().dot(N_) < .4: continue
        z0 = q.z + (1.4 if at != 1 else .4); C_ = [q + T_ * (w / 2 * i) + Vector((0, 0, z0 - q.z + j)) for i in (-1, 1) for j in (0, h)]
        if any(abs(s.ray_cast(DG, Vector((*c_.to_2d(), q.z + 30)), BAS)[1].z - q.z) > .8 for c_ in C_[::2]) or any((s.ray_cast(DG, CP, (c_ - CP).normalized())[1] - CP).length < (c_ - CP).length - 2 for c_ in C_ if s.ray_cast(DG, CP, (c_ - CP).normalized())[0]): continue
        a_, b_, _p = proj(*local(q.x, q.y), z0, CAM)
        if any(abs(a_ - i) < 44 and abs(b_ - j) < 34 for i, j in VUS): continue
        VUS.append((a_, b_)); F = Fr(*(q - T_ * (w / 2)).to_2d(), T_.x, T_.y); E_.boite(F, 0, w, -.5, 0, z0, z0 + h, 3, "hbgdr"); E_.pan(F, .06, w - .06, z0 + .06, z0 + h - .06, .02, at, uv4((UVH, UVV, UVP)[at](k)), k=g_); [E_.boite(F, i - .12, i + .12, -.4, -.16, q.z - .1, z0, 3, "agdr") for i in (w * .15, w * .85)]
    if VUS:
        MT = [enseigne("T_h", "atlas_h.png"), enseigne("T_v", "atlas_v.png"), enseigne("T_p", "atlas_p.png", 5.5), uni("B_caisson", (.05, .05, .055), .4, .5, .2)]; [setattr(m_.cycles, "emission_sampling", 'NONE') for m_ in MT[:3]]; E_.objet("toits_loin", MT).lightgroup = "ens_loin"
    print("enseignes de toit", len(VUS), "essais", _ + 1, flush=True)
    # ------------------------------------------------ ciel, camera, rendu
    w = bpy.data.worlds.new("w"); s.world = w; w.use_nodes = True; t = w.node_tree; t.nodes.clear(); g = G(t); tc = g.n('TexCoord'); x, y, z = g.xyz(tc.outputs['Generated']); h_ = g.m('POWER', g.liss(z, .42, -.02), 3); c = g.mix(h_, (.0011, .0011, .0015, 1), (.0115, .0092, .0090, 1)); LP = g.n('LightPath'); k = g.mx(X(g, LP.outputs['Is Camera Ray']), X(g, LP.outputs['Is Glossy Ray'])); am = g.mix(h_, (.050, .050, .058, 1), (.125, .100, .085, 1)); ma = g.n('Mapping'); t.links.new(tc.outputs['Generated'], ma.inputs[0]); ma.inputs['Rotation'].default_value = (0, 0, math.radians(float(opt.get("rc", -100)))); en = g.n('TexEnvironment', image=bpy.data.images.load(RACINE + "ville/ciel_bund.exr")); t.links.new(ma.outputs[0], en.inputs[0])        # vrai panorama de ville de nuit : il eclaire et se reflete ; la camera, elle, voit un ciel noir de pluie
    q = g.n('VectorMath', operation='SCALE'); t.links.new(en.outputs[0], q.inputs[0]); g.lie(q.inputs['Scale'], X(g, LP.outputs['Is Glossy Ray']) * (float(opt.get("refl", .24)) - float(opt.get("amb", .58))) + float(opt.get("amb", .58))); c = g.mix(X(g, LP.outputs['Is Camera Ray']), q.outputs[0], c); b = g.n('Background'); t.links.new(c, b.inputs[0]); b.inputs[1].default_value = 1; o_ = g.n('OutputWorld'); t.links.new(b.outputs[0], o_.inputs[0]); w.lightgroup = "ciel"
    c = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); COL.objects.link(c); s.camera = c; c.location = CAM["pos"]; c.data.lens = CAM["f"]; c.data.clip_end = 9000; c.data.clip_start = .5; c.rotation_euler = (math.radians(90 - CAM["inc"]), 0, math.radians(CAM["lacet"]))
    r = s.render; r.engine = 'CYCLES'; y_ = s.cycles; y_.samples = int(opt.get("n", 24)); y_.use_adaptive_sampling = True; y_.adaptive_threshold = float(opt.get("seuil", .03)); y_.use_denoising = True; y_.max_bounces = 5; y_.diffuse_bounces = 2; y_.glossy_bounces = 3; y_.transmission_bounces = 4; y_.transparent_max_bounces = 8; y_.sample_clamp_indirect = 4; y_.sample_clamp_direct = 0; y_.caustics_reflective = False; y_.caustics_refractive = False; y_.use_light_tree = True; y_.blur_glossy = .6; r.use_persistent_data = False; r.threads_mode = 'AUTO'
    r.resolution_x, r.resolution_y = int(opt.get("l", 960)), int(opt.get("ht", 540)); s.view_settings.view_transform = 'AgX'; s.view_settings.look = opt.get("look", "AgX - Medium High Contrast"); s.view_settings.exposure = float(opt.get("exp", .4))
    if "zone" in opt: a = [float(v) for v in opt["zone"].split(",")]; r.use_border = True; r.use_crop_to_border = True; r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = a[0], a[2], 1 - a[3], 1 - a[1]
    if opt.get("exr"): s.view_layers[0].use_pass_z = True; r.image_settings.media_type = 'MULTI_LAYER_IMAGE'; r.image_settings.file_format = 'OPEN_EXR_MULTILAYER'; r.image_settings.color_depth = '16'
    else: r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 94
    r.filepath = out; print("objets", len(bpy.data.objects), NB, "faces uniques", sum(len(m_.polygons) for m_ in bpy.data.meshes if m_.users), round(time.time() - T0, 1), flush=True)
    if "liste" in opt: import collections; C_ = collections.Counter(q.data.name for q in COL.objects if q.type == 'MESH'); open(opt["liste"], "w").write("\n".join(f"{n} {k}" for n, k in sorted(C_.items())))
    if "blend" in opt: bpy.ops.wm.save_as_mainfile(filepath=opt["blend"])
    if "seq" in opt:            # sequence : seq=61 de=0 a=60 ; une image tous les 1/(seq-1) du trajet, les calques bruts sont debruites ensuite
        N = int(opt["seq"]); y_.use_denoising = False; s.view_layers[0].cycles.denoising_store_passes = s.view_layers[0].use_pass_mist = True; b_ = s.world.mist_settings; b_.start, b_.depth, b_.falloff = 0, 3000, 'INVERSE_QUADRATIC'; r.use_persistent_data = True; os.makedirs(out, exist_ok=True)
        for i in range(int(opt.get("de", 0)), int(opt.get("a", N - 1)) + 1, int(opt.get("pas", 1))):
            p = f"{out}/c{i:03d}.exr"
            if os.path.exists(p): continue
            k = plan.trajet(i / (N - 1)); c.location = k["pos"]; c.rotation_euler = (math.radians(90 - k["inc"]), 0, math.radians(k["lacet"])); y_.seed = i; r.filepath = p + ".tmp.exr"; t1 = time.time(); bpy.ops.render.render(write_still=True); os.replace(r.filepath, p); print("IMAGE", i, round(time.time() - t1, 1), flush=True)
        sys.exit()
    if opt.get("rendu", "1") == "1": t1 = time.time(); bpy.ops.render.render(write_still=True); print("RENDU", round(time.time() - t1, 1), "total", round(time.time() - T0, 1), flush=True)
