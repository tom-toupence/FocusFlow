# Vehicules en metres, avant vers +X, feux allumes : python prep_vehic.py sortie.blend
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from prep_ville import *
import random
out = sys.argv[1]; bpy.ops.wm.read_factory_settings(use_empty=True); rnd = random.Random(3); G_ = []; TXV = RACINE + "tokyo/tex/"
def mat(nom, col, rug=.4, met=0, coat=0, em=None, f=0):
    m = bpy.data.materials.get(nom)
    if m: return m
    m = bpy.data.materials.new(nom); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]; b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rug; b.inputs['Metallic'].default_value = met; b.inputs['Coat Weight'].default_value = coat; b.inputs['Coat Roughness'].default_value = .06
    if em: b.inputs['Emission Color'].default_value = (*em, 1); b.inputs['Emission Strength'].default_value = f
    m.cycles.emission_sampling = 'NONE' if em else 'AUTO'; return m
PH_ = mat("V_phare", (.8, .8, .8), .2, em=(1, .95, .86), f=55); FE = mat("V_feu", (.3, .01, .01), .2, em=(1, .02, .01), f=14); VI = mat("V_vitre", (.012, .014, .016), .05); NOI = mat("V_noir", (.012, .012, .013), .5); GRI = mat("V_gris", (.34, .35, .36), .55); CHR = mat("V_chrome", (.6, .6, .6), .2, 1)
def feux(o, zav=.62, zar=.78, ec=.72, tl=.30, th=.13, blocs=True):
    """phares blancs et feux rouges poses sur la carrosserie (lancer de rayon), un peu inclines vers le haut"""
    from mathutils.bvhtree import BVHTree
    me = o.data; v = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", v); v = v.reshape(-1, 3); lo, hi = v.min(0), v.max(0); W = (hi[1] - lo[1]) / 2; bm = bmesh.new(); bm.from_mesh(me); ar = BVHTree.FromBMesh(bm); n0 = len(me.materials); me.materials.append(PH_); me.materials.append(FE)
    for s, x0, z, mi in ((1, hi[0], zav, n0), (-1, lo[0], zar, n0 + 1)):
        for c in (-1, 1):
            y = c * W * ec; P = []
            for dy, dz in ((-tl / 2, -th / 2), (tl / 2, -th / 2), (tl / 2, th / 2), (-tl / 2, th / 2)):
                r = ar.ray_cast(Vector((x0 + s * 2, y + dy, z + dz)), Vector((-s, 0, 0)), 4.); P.append(r[0].x if r[0] is not None and abs(r[0].x - x0) < .55 else None)
            q = [p for p in P if p is not None] or [x0 - s * .1]; m_ = max(q) if s > 0 else min(q); X_ = [(p if p is not None else m_) + s * .02 for p in P]
            f = bm.faces.new([bm.verts.new((X_[i], y + dy, z + dz)) for i, (dy, dz) in enumerate(((-tl / 2, -th / 2), (tl / 2, -th / 2), (tl / 2, th / 2), (-tl / 2, th / 2)))]); f.material_index = mi; f.normal_update()
            if f.normal.x * s < 0: f.normal_flip()
    bm.to_mesh(me); bm.free()
def fin(o, nom, cl): o.name = o.data.name = nom; o["genre"] = cl; G_.append(o); bpy.context.view_layer.update(); print(nom, [round(d, 2) for d in o.dimensions], len(o.data.polygons), flush=True)
def boite(bm, x0, x1, y0, y1, z0, z1, m, ch=.04):
    v = [bm.verts.new(p) for p in ((x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0 + ch, y0 + ch, z1), (x1 - ch, y0 + ch, z1), (x1 - ch, y1 - ch, z1), (x0 + ch, y1 - ch, z1))]
    for q in ((0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)): bm.faces.new([v[i] for i in q]).material_index = m
# --- bus
b0 = joint("050e8acd", "bus", 10.4 / 63.31)[0]; me0 = b0.data; print("bus", [round(d, 2) for d in b0.dimensions])
for nom, toit in (("vert", (.62, .66, .58)), ("bleu", (.70, .73, .76)), ("rouge", (.56, .58, .60)), ("orange", (.70, .69, .65))):
    me = me0.copy(); o = bpy.data.objects.new("bus_" + nom, me); bpy.context.scene.collection.objects.link(o); me.transform(Matrix.Scale(2.62 / b0.dimensions.y, 4, (0, 1, 0)) @ Matrix.Scale(3.02 / b0.dimensions.z, 4, (0, 0, 1))); bpy.context.view_layer.update()
    m = bpy.data.materials.new("V_bus_" + nom); m.use_nodes = True; t = m.node_tree; b = t.nodes["Principled BSDF"]; c = t.nodes.new('ShaderNodeTexImage'); c.image = bpy.data.images.load(TXV + f"bus_{nom}_c.png"); e = t.nodes.new('ShaderNodeTexImage'); e.image = bpy.data.images.load(TXV + f"bus_{nom}_e.png"); t.links.new(c.outputs[0], b.inputs['Base Color']); t.links.new(e.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = 2.4; b.inputs['Roughness'].default_value = .35; b.inputs['Coat Weight'].default_value = 1; b.inputs['Coat Roughness'].default_value = .07; m.cycles.emission_sampling = 'NONE'
    me.materials.clear(); [me.materials.append(x) for x in (m, mat("V_toit_" + nom, toit, .45, 0, 1), GRI, NOI)]; top = max(v.co.z for v in me.vertices); L, W = o.dimensions.x / 2, o.dimensions.y / 2
    for p in me.polygons: p.material_index = 1 if p.normal.z > .55 and p.center.z > top * .8 else 0
    bm = bmesh.new(); bm.from_mesh(me)
    boite(bm, -L * .52, -L * .05, -W * .62, W * .62, top - .02, top + .27, 1, .10); boite(bm, L * .28, L * .42, -W * .3, W * .3, top - .02, top + .12, 1, .05); boite(bm, -L * .88, -L * .66, -W * .5, W * .5, top - .02, top + .10, 2, .03); boite(bm, L * .02, L * .14, -W * .34, W * .34, top - .02, top + .07, 2, .02)
    for i in range(7): x = -L * .49 + i * L * .063; boite(bm, x, x + .1, -W * .52, W * .52, top + .262, top + .275, 3, .0)
    bm.to_mesh(me); bm.free(); feux(o, .62, .95, .74, .42, .18); fin(o, "bus_" + nom, "bus")
bpy.data.objects.remove(b0)
# --- pack : chaque carrosserie est decoupee dans les pieces communes
avant = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f"{SK}1d942e1a_gltf/scene.gltf"); bpy.context.view_layer.update(); new = [o for o in bpy.data.objects if o not in avant and o.type == 'MESH']; V, F, MI, MN, UV = [], [], [], [], []; nv = 0
bod = []
for o in new:
    me = o.data; a = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", a); M_ = np.array(o.matrix_world); a = a.reshape(-1, 3) @ M_[:3, :3].T + M_[:3, 3]; nm = me.materials[0].name; MN.append(nm); k = len(MN) - 1
    if nm.startswith("blinn"): bod.append((a.min(0), a.max(0), k, len(me.polygons)))
    F += [[nv + i for i in p.vertices] for p in me.polygons]; uv = np.zeros(len(me.loops) * 2, np.float32); me.uv_layers.active and me.uv_layers.active.data.foreach_get("uv", uv); uv = uv.reshape(-1, 2); UV += [uv[p.loop_start:p.loop_start + p.loop_total] for p in me.polygons]; MI += [k] * len(me.polygons); V.append(a); nv += len(a)
V = np.concatenate(V); C = np.array([V[f].mean(0) for f in F]); [bpy.data.objects.remove(o) for o in set(bpy.data.objects) - avant]
print("materiaux communs", sorted({m for m in MN if not m.startswith("blinn")}))
PEINT = [("blanc", (.78, .78, .76)), ("noir", (.010, .010, .012)), ("argent", (.42, .43, .45)), ("gris", (.10, .105, .115)), ("nuit", (.012, .022, .07)), ("rouge", (.30, .012, .016)), ("beige", (.46, .40, .30))]
from PIL import Image
def masque(typ, img):
    """vitres du pack : zones grises sur la variante de couleur vive"""
    a = np.asarray(Image.open(img).convert("RGB")).astype(np.float32) / 255; mx, mn_ = a.max(2), a.min(2); m = (a[..., 2] > a[..., 0] * .72) & (mx > .10) & (mx < .52); Image.fromarray((m * 255).astype(np.uint8)).resize((1024, 1024), Image.LANCZOS).save(TXV + f"auto_{typ}.png")
VIF = {"berl": "blinn31SG", "citad": "blinn3SG", "mini": "blinn15SG", "four": "blinn28SG", "fior": "blinn20SG"}
def peinture(typ, nc, col):
    nom = f"V_p_{typ}_{nc}"
    if nom in bpy.data.materials: return bpy.data.materials[nom]
    m = bpy.data.materials.new(nom); m.use_nodes = True; t = m.node_tree; b = t.nodes["Principled BSDF"]; i = t.nodes.new('ShaderNodeTexImage'); i.image = bpy.data.images.load(TXV + f"auto_{typ}.png", check_existing=True); i.image.colorspace_settings.name = 'Non-Color'; g = G(t); g.lie(b.inputs['Base Color'], g.mix(i.outputs[0], (*col, 1), (.010, .012, .014, 1))); g.lie(b.inputs['Roughness'], .36 - .30 * X(g, i.outputs[0])); b.inputs['Coat Weight'].default_value = 1; b.inputs['Coat Roughness'].default_value = .06; b.inputs['Metallic'].default_value = .3 if nc in ("argent", "gris") else 0; return m
import json
_j = json.load(open(f"{SK}1d942e1a_gltf/scene.gltf")); _t = {m["name"]: m["pbrMetallicRoughness"].get("baseColorTexture") for m in _j["materials"]}
for typ, nm in VIF.items(): masque(typ, f"{SK}1d942e1a_gltf/" + _j["images"][_j["textures"][_t[nm]["index"]]["source"]]["uri"])
def genre(nm):
    n = nm.lower(); return VI if "glass" in n or "vitr" in n or "window" in n else CHR if "chrom" in n or "rim" in n else FE if "red" in n else NOI
for typ, (lx, ly) in (("berl", (1.5, 4.15)), ("citad", (1.7, 3.48)), ("mini", (3.55, 1.5)), ("four", (4.26, 1.8)), ("fior", (3.15, 1.23))):
    q = next(b for b in bod if abs(b[1][0] - b[0][0] - lx) < .06 and abs(b[1][1] - b[0][1] - ly) < .06); lo, hi = q[0].copy(), q[1].copy(); lo[:2] -= .13; hi[:2] += .13; S = [i for i in range(len(F)) if (C[i][:2] > lo[:2]).all() and (C[i][:2] < hi[:2]).all()]; long_y = ly > lx
    idx = {}; vs = []; fs = []; mi = []
    for i in S:
        g = []
        for v in F[i]:
            if v not in idx: idx[v] = len(vs); vs.append(V[v])
            g.append(idx[v])
        fs.append(g); mi.append(MI[i])
    vs = np.array(vs); c = (vs.min(0) + vs.max(0)) / 2; vs = vs - (c[0], c[1], vs.min(0)[2]); vs = vs[:, [1, 0, 2]] * (1, -1, 1) if long_y else vs; vs = vs * ((-1, -1, 1) if typ == "four" else (1, 1, 1)); ech = {"berl": 4.75, "citad": 4.05, "mini": 3.9, "four": 4.7, "fior": 3.9}[typ] / np.ptp(vs[:, 0]); vs = vs * ech
    for j, (nc, col) in enumerate(PEINT if typ != "fior" else PEINT[:4]):
        me = bpy.data.meshes.new(typ); me.from_pydata(vs.tolist(), [], fs); u = sorted(set(mi)); 
        for k in u: me.materials.append(peinture(typ, nc, col) if MN[k].startswith("blinn") else genre(MN[k]))
        uvl = me.uv_layers.new(name="UVMap"); uvl.data.foreach_set("uv", np.concatenate([UV[i] for i in S]).ravel())
        me.polygons.foreach_set("material_index", [u.index(k) for k in mi]); me.update(); o = bpy.data.objects.new(f"{typ}_{nc}", me); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.update(); feux(o, .58, .72); fin(o, f"{typ}_{nc}", "auto")
# --- utilitaires detailles
for k, nom, ech, rz, cl, zz in (("09d718c9", "van92", 1, 0, "auto", (.82, .86)), ("663a0953", "camion95", 1, 0, "camion", (.76, .62)), ("3be03b6a", "camion07", 1, 0, "camion", (.8, .62)), ("9c23175b", "delica", 1, 90, "auto", (.78, .9)), ("0203f5e1", "minicab", 3.39 / 9.18, 180, "auto", (.62, .62))):
    o = joint(k, nom, ech, rz)[0]; feux(o, *zz); fin(o, nom, cl)
# taxis japonais : berline, trois livrees, lanterne de toit
with bpy.data.libraries.load(RACINE + "ville/lib_vehicules.blend", link=False) as (a_, b_): b_.objects = ["taxi"]
t0 = b_.objects[0]; bpy.context.scene.collection.objects.link(t0); n_ = len(t0.data.materials); ai = np.zeros(n_)
for p_ in t0.data.polygons: ai[p_.material_index] += p_.area * (p_.center.z > 1.38) * (p_.normal.z > .8)
corps = int(np.argmax([v if not any(k in t0.data.materials[i].name.lower() for k in ("glass", "tire", "wheel", "interior", "seat")) else 0 for i, v in enumerate(ai)])); print("carrosserie du taxi", t0.data.materials[corps].name)
LT = mat("V_lanterne", (1, .95, .8), .4, em=(1, .84, .50), f=3.2)
for nom, c_ in (("noir", (.012, .012, .015)), ("jaune", (.72, .40, .02)), ("bleu", (.02, .06, .28))):
    o = t0.copy(); o.data = t0.data.copy(); bpy.context.scene.collection.objects.link(o); o.data.materials[corps] = mat("V_taxi_" + nom, c_, .18); me = o.data; bm = bmesh.new(); bm.from_mesh(me); me.materials.append(LT); r_ = bmesh.ops.create_cube(bm, size=1, matrix=Matrix.Translation((.05, 0, 1.60)) @ Matrix.Diagonal((.16, .52, .13, 1)))
    for f_ in {f for v in r_["verts"] for f in v.link_faces}: f_.material_index = len(me.materials) - 1
    bm.to_mesh(me); bm.free(); bpy.context.view_layer.update(); fin(o, "attente_" + nom, "gare"); o = o.copy(); o.data = o.data.copy(); bpy.context.scene.collection.objects.link(o); feux(o, .60, .74); fin(o, "taxi_" + nom, "taxi")   # _gare : a l'arret, feux eteints
bpy.data.objects.remove(t0)
bpy.data.libraries.write(out, set(G_), fake_user=True); print("ecrit", len(G_))
