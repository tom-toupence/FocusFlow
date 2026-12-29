# Ajoute des pieces eclairees derriere les fenetres des immeubles : python prep_hk.py sortie.blend
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from chemins import *
import bpy, bmesh, sys, random, numpy as np
from mathutils import Vector
V = RACINE + "ville/"; bpy.ops.wm.read_factory_settings(use_empty=True); O = []
for f in ("lib_hk1.blend", "lib_hk2.blend"):
    with bpy.data.libraries.load(V + f) as (a, b): b.objects = list(a.objects)
    O += b.objects
m = bpy.data.materials.new("M_pieces"); m.use_nodes = True
for o in O:
    me = o.data; rnd = random.Random(hash(o.name) % 999 + 5); ig = [x.name for x in me.materials].index(next(x.name for x in me.materials if x.name.startswith("glass"))); me.materials.append(m); im = len(me.materials) - 1; bm = bmesh.new(); bm.from_mesh(me); uv = bm.loops.layers.uv.active; col = bm.loops.layers.float_color.new("lum"); F = [f for f in bm.faces if f.material_index == ig]; vu = set(); G = []
    pos = {}
    for f in F:
        for v in f.verts: pos.setdefault(tuple(round(c, 3) for c in v.co), []).append(f)
    for f in F:
        if f in vu: continue
        g, p = [], [f]; vu.add(f)
        while p:
            q = p.pop(); g.append(q)
            for v in q.verts:
                for h in pos[tuple(round(c, 3) for c in v.co)]:
                    if h not in vu and h.normal.dot(f.normal) > .9: vu.add(h); p.append(h)
        G.append(g)
    n = 0; taille = []
    for g in G:
        no = sum((f.normal * f.calc_area() for f in g), Vector()); 
        if no.length < .01 or abs(no.normalized().z) > .5: continue
        no.normalize(); t = Vector((0, 0, 1)).cross(no).normalized(); P = [v.co for f in g for v in f.verts]; a0, a1 = min(p.dot(t) for p in P), max(p.dot(t) for p in P); z0, z1 = min(p.z for p in P), max(p.z for p in P); c = sum((p for p in P), Vector()) / len(P); taille.append((a1 - a0, z1 - z0))
        if rnd.random() > .62: continue
        ex = .06; pr = .11; base = c - no * pr; A = [base + t * (a - c.dot(t)) + Vector((0, 0, z - c.z)) for a, z in ((a0 - ex, z0 - ex), (a1 + ex, z0 - ex), (a1 + ex, z1 + ex), (a0 - ex, z1 + ex))]
        f = bm.faces.new([bm.verts.new(p) for p in A]); f.material_index = im; f.normal_update()
        if f.normal.dot(no) < 0: f.normal_flip()
        k = rnd.randrange(32); u0, v0 = (k % 8) / 8, 1 - (k // 8 + 1) / 4; larg = (a1 - a0) / max(z1 - z0, .01); e = 2 ** rnd.gauss(0, .9); te = rnd.choice([(1, .78, .52), (1, .84, .62), (1, .92, .80), (.86, .95, 1), (.80, 1, .92), (1, .70, .42)]); fr = rnd.uniform(0, .12)
        for l in f.loops: 
            a = (l.vert.co.dot(t) - (a0 - ex)) / (a1 - a0 + 2 * ex); b = (l.vert.co.z - (z0 - ex)) / (z1 - z0 + 2 * ex); l[uv].uv = (u0 + (.01 + .98 * a) / 8, v0 + (.12 + .80 * b) / 4); l[col] = (te[0] * e, te[1] * e, te[2] * e, 1)
        n += 1
    bm.to_mesh(me); bm.free(); T = np.array(taille); print(o.name, "fenetres", len(G), "allumees", n, "taille mediane", np.median(T, axis=0).round(2) * 3)
bpy.data.libraries.write(V + "lib_hk.blend", set(O), fake_user=True)
