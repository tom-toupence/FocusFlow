# Passants en marche (poses extraites de l'animation) avec parapluies : python prep_foule.py sortie.blend
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from chemins import *
import bpy, bmesh, math, random, numpy as np
from mathutils import Matrix, Vector
out = sys.argv[1]; rnd = random.Random(5); bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene
bpy.ops.import_scene.gltf(filepath=RACINE + "assets/sk/4fe76fde_gltf/scene.gltf"); P = [o for o in bpy.data.objects if o.type == 'MESH' and "Icosphere" not in o.name]; print("passants", len(P), "images", s.frame_start, s.frame_end, [a.name for a in bpy.data.actions][:3], [tuple(a.frame_range) for a in bpy.data.actions][:2])
def mat(nom, col, rug=.5, alpha=1.0, trans=False):
    m = bpy.data.materials.new(nom); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); N = t.nodes.new; b = N('ShaderNodeBsdfPrincipled'); b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rug; b.inputs['Coat Weight'].default_value = .8; b.inputs['Coat Roughness'].default_value = .12; o = N('ShaderNodeOutputMaterial')
    if trans:       # vinyle transparent ou toile fine : la lumiere passe en partie
        tr = N('ShaderNodeBsdfTranslucent'); tr.inputs[0].default_value = (*[min(1, c * 1.5) for c in col], 1); x = N('ShaderNodeMixShader'); x.inputs[0].default_value = .4; t.links.new(b.outputs[0], x.inputs[1]); t.links.new(tr.outputs[0], x.inputs[2]); f = x
    else: f = b
    if alpha < 1: a = N('ShaderNodeBsdfTransparent'); y = N('ShaderNodeMixShader'); y.inputs[0].default_value = alpha; t.links.new(a.outputs[0], y.inputs[1]); t.links.new(f.outputs[0], y.inputs[2]); f = y
    t.links.new(f.outputs[0], o.inputs[0]); return m
VIN = mat("P_vinyle", (.80, .84, .86), .12, .34); MET = mat("P_metal", (.5, .5, .5), .3)
COUL = [mat(f"P_toile{i}", c, .35, 1, True) for i, c in enumerate(((.012, .012, .014), (.015, .025, .07), (.35, .02, .03), (.60, .58, .54), (.03, .10, .07), (.65, .38, .04), (.45, .20, .30), (.05, .20, .32)))]
def parapluie(bm, c, r, inc, m, n=8, k=4):
    """dome a 8 baleines, bords legerement creuses"""
    M = Matrix.Translation(c) @ Matrix.Rotation(inc, 4, 'Y') @ Matrix.Rotation(rnd.random() * 6, 4, 'Z'); R = []; h = r * .42; seg = n * 2
    for i in range(1, k + 1):
        a = i / k; L = []
        for j in range(seg): th = 2 * math.pi * j / seg; q = 1 if j % 2 == 0 else (1 - .07 * a); z = h * (1 - a ** 2.1) - (0 if j % 2 == 0 else .012 * a); L.append(bm.verts.new(M @ Vector((r * a * q * math.cos(th), r * a * q * math.sin(th), z))))
        R.append(L)
    t = bm.verts.new(M @ Vector((0, 0, h + .02))); F = [bm.faces.new((t, R[0][j], R[0][(j + 1) % seg])) for j in range(seg)]
    for i in range(k - 1): F += [bm.faces.new((R[i][j], R[i + 1][j], R[i + 1][(j + 1) % seg], R[i][(j + 1) % seg])) for j in range(seg)]
    for f in F: f.material_index = m; f.smooth = True
    a = [bm.verts.new(M @ Vector((x, y, z))) for z in (h, -.78) for x, y in ((-.008, -.008), (.008, -.008), (.008, .008), (-.008, .008))]
    for i in range(4): bm.faces.new((a[i], a[(i + 1) % 4], a[4 + (i + 1) % 4], a[4 + i])).material_index = m + 1
G, n = [], 0
for img in (3, 9, 15, 21, 27):
    s.frame_set(min(img, s.frame_end)); dg = bpy.context.evaluated_depsgraph_get()
    for o in P:
        e = o.evaluated_get(dg); me = bpy.data.meshes.new_from_object(e, depsgraph=dg); me.transform(o.matrix_world); a = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", a); a = a.reshape(-1, 3); lo, hi = a.min(0), a.max(0); d = hi - lo
        if n < 3: print("dims pose", d.round(2))
        c = Vector(((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, lo[2])); me.transform(Matrix.Translation(-c)); ech = rnd.uniform(1.58, 1.80) / d[2]; me.transform(Matrix.Scale(ech, 4)); bm = bmesh.new(); bm.from_mesh(me); H = d[2] * ech; q = rnd.random(); mats = list(me.materials)
        if n % 6 != 5: mats += [VIN if q < .5 else COUL[0] if q < .68 else rnd.choice(COUL[1:]), MET]; parapluie(bm, Vector((rnd.uniform(-.1, .1), rnd.uniform(-.1, .1), H + rnd.uniform(.03, .16))), rnd.uniform(.5, .62), rnd.uniform(-.2, .2), len(mats) - 2)
        nm = f"passant{n:02d}"; w = bpy.data.meshes.new(nm); bm.to_mesh(w); bm.free(); [w.materials.append(m) for m in mats]; G.append(bpy.data.objects.new(nm, w)); n += 1
bpy.data.libraries.write(out, set(G), fake_user=True); print("ecrit", len(G), "faces", sum(len(o.data.polygons) for o in G))
