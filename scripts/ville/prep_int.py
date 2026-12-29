# Separe le pack d'interieurs de 99.Miles (CC-BY 4.0) en pieces
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from chemins import *
import bpy, numpy as np
from mathutils import Vector, Matrix
bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; bpy.ops.import_scene.gltf(filepath=RACINE + "assets/sk/348da01c_gltf/scene.gltf"); bpy.context.view_layer.update()
for o in s.objects:
    if o.type == 'MESH': print("OBJ", o.name, [round(x, 2) for x in o.dimensions], len(o.data.polygons), [m.name for m in o.data.materials])
o = next(q for q in s.objects if q.type == 'MESH' and "Interiors" in q.name); me = o.data.copy(); me.transform(o.matrix_world); co = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
par = list(range(len(me.vertices)))
def f(i):
    while par[i] != i: par[i] = par[par[i]]; i = par[i]
    return i
_, key = np.unique(np.round(co / .002).astype(int), axis=0, return_inverse=True); prem = {}
for i, k in enumerate(key.ravel()):
    if k in prem: par[f(i)] = f(prem[k])
    else: prem[k] = i
for p in me.polygons:
    a = f(p.vertices[0])
    for v in p.vertices[1:]: par[f(v)] = a
r = np.array([f(i) for i in range(len(par))]); ids = np.unique(r); B = [(co[r == i].min(0), co[r == i].max(0), [i]) for i in ids]; print("morceaux", len(B))
ch = True
while ch:
    ch = False
    for i in range(len(B)):
        for j in range(i + 1, len(B)):
            a, b = B[i], B[j]
            if np.all(a[0] < b[1] - .01) and np.all(b[0] < a[1] - .01): B[i] = (np.minimum(a[0], b[0]), np.maximum(a[1], b[1]), a[2] + b[2]); B.pop(j); ch = True; break
        if ch: break
print("pieces", len(B)); garde = []
import bmesh
for n, (lo, hi, l) in enumerate(sorted(B, key=lambda b: (round(b[0][0]), b[0][1]))):
    S = set(l); bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[v for v in bm.verts if r[v.index] not in S], context='VERTS'); q = bpy.data.meshes.new(f"int{n:02d}"); bm.to_mesh(q); 
    for m in me.materials: q.materials.append(m)
    nm = sum((f.normal * f.calc_area() for f in bm.faces), Vector()); bm.free(); q.transform(Matrix.Translation(-Vector(((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, lo[2])))); ob = bpy.data.objects.new(f"int{n:02d}", q); s.collection.objects.link(ob); garde.append(ob); print(ob.name, "dim", np.round(hi - lo, 2), "ouverture", [round(x, 1) for x in nm], len(q.polygons), "lo", np.round(lo, 1))
bpy.ops.file.pack_all(); bpy.data.libraries.write(RACINE + "ville/lib_int.blend", set(garde), fake_user=True)
