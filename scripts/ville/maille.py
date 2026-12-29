# Constructeur de maillage par facade : F = repere (origine, U vers la droite vu de la rue, N vers l'exterieur)
import bpy, math, numpy as np
UV0 = ((0, 0), (1, 0), (1, 1), (0, 1))
class Fr:
    def __init__(s, ox, oy, ux, uy): s.o = (ox, oy); s.u = (ux, uy); s.n = (uy, -ux)
    def __call__(s, u, n, z): return (s.o[0] + s.u[0] * u + s.n[0] * n, s.o[1] + s.u[1] * u + s.n[1] * n, z)
    def dec(s, u, n=0): x, y, _ = s(u, n, 0); return Fr(x, y, *s.u)
def cotes(L, P): return {"av": (Fr(0, 0, 1, 0), L), "dr": (Fr(L, 0, 0, 1), P), "ar": (Fr(L, P, -1, 0), L), "ga": (Fr(0, P, 0, -1), P)}
class Maille:
    def __init__(s): s.v, s.f, s.m, s.t, s.c, s.k = [], [], [], [], [], []
    def q(s, a, b, c, d, m, uv=UV0, col=(1, 1, 1), k=1.0): n = len(s.v); s.v += (a, b, c, d); s.f.append((n, n + 1, n + 2, n + 3)); s.m.append(m); s.t += uv; s.c.append(col); s.k.append(k)
    def pan(s, F, u0, u1, z0, z1, n, m, uv=UV0, **kw): s.q(F(u0, n, z0), F(u1, n, z0), F(u1, n, z1), F(u0, n, z1), m, uv, **kw)
    def boite(s, F, u0, u1, n0, n1, z0, z1, m, faces="avhbgd", **kw):
        """a avant, r arriere, h haut, b bas, g gauche, d droite"""
        P = F
        if "a" in faces: s.q(P(u0, n1, z0), P(u1, n1, z0), P(u1, n1, z1), P(u0, n1, z1), m, **kw)
        if "r" in faces: s.q(P(u1, n0, z0), P(u0, n0, z0), P(u0, n0, z1), P(u1, n0, z1), m, **kw)
        if "h" in faces: s.q(P(u0, n1, z1), P(u1, n1, z1), P(u1, n0, z1), P(u0, n0, z1), m, **kw)
        if "b" in faces: s.q(P(u0, n0, z0), P(u1, n0, z0), P(u1, n1, z0), P(u0, n1, z0), m, **kw)
        if "g" in faces: s.q(P(u0, n0, z0), P(u0, n1, z0), P(u0, n1, z1), P(u0, n0, z1), m, **kw)
        if "d" in faces: s.q(P(u1, n1, z0), P(u1, n0, z0), P(u1, n0, z1), P(u1, n1, z1), m, **kw)
    def tige(s, a, b, r, m, **kw):
        """barre carree entre deux points"""
        d = [b[i] - a[i] for i in range(3)]; l = math.sqrt(sum(x * x for x in d)) or 1; d = [x / l for x in d]; h = (0, 0, 1) if abs(d[2]) < .9 else (1, 0, 0); p = (d[1] * h[2] - d[2] * h[1], d[2] * h[0] - d[0] * h[2], d[0] * h[1] - d[1] * h[0]); lp = math.sqrt(sum(x * x for x in p)); p = [x / lp * r for x in p]; q = (d[1] * p[2] - d[2] * p[1], d[2] * p[0] - d[0] * p[2], d[0] * p[1] - d[1] * p[0])
        A, B = [[tuple(c[i] + sx * p[i] + sy * q[i] for i in range(3)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for c in (a, b)]
        for i in range(4): j = (i + 1) % 4; s.q(A[i], A[j], B[j], B[i], m, **kw)
        s.q(*B, m, **kw)
    def mur(s, F, u0, u1, z0, z1, trous, m, n=0):
        """mur perce : trous = [(u0, u1, z0, z1)]"""
        us = sorted({u0, u1, *[min(max(t[i], u0), u1) for t in trous for i in (0, 1)]}); zs = sorted({z0, z1, *[min(max(t[i], z0), z1) for t in trous for i in (2, 3)]})
        for a, b in zip(zs, zs[1:]):
            if b - a < 1e-4: continue
            d = None; zc = (a + b) / 2
            for i, (c, e) in enumerate(zip(us, us[1:])):
                uc = (c + e) / 2; plein = not any(t[0] < uc < t[1] and t[2] < zc < t[3] for t in trous)
                if plein and d is None: d = c
                if not plein and d is not None: s.pan(F, d, c, a, b, n, m); d = None
            if d is not None: s.pan(F, d, us[-1], a, b, n, m)
    def cyl(s, x, y, z0, z1, r, m, seg=14, bout=True):
        A, B = [[(x + r * math.cos(2 * math.pi * i / seg), y + r * math.sin(2 * math.pi * i / seg), z) for i in range(seg)] for z in (z0, z1)]
        for i in range(seg): j = (i + 1) % seg; s.q(A[i], A[j], B[j], B[i], m)
        if bout:
            for i in range(0, seg - 2, 2): s.q(B[0], B[i + 1], B[i + 2], B[min(i + 3, seg - 1)], m)
    def tour(s, x, y, prof, seg=20):
        """solide de revolution : prof = [(rayon, z, matiere)]"""
        A = [[(x + r * math.cos(2 * math.pi * i / seg), y + r * math.sin(2 * math.pi * i / seg), z) for i in range(seg)] for r, z, _ in prof]
        for a, b, p in zip(A, A[1:], prof[1:]): [s.q(a[i], a[(i + 1) % seg], b[(i + 1) % seg], b[i], p[2]) for i in range(seg)]
    def objet(s, nom, mats, lier=True):
        me = bpy.data.meshes.new(nom); v = np.array(s.v, np.float32); nf = len(s.f); me.vertices.add(len(v)); me.vertices.foreach_set("co", v.ravel()); me.loops.add(nf * 4); me.loops.foreach_set("vertex_index", np.array(s.f, np.int32).ravel()); me.polygons.add(nf); me.polygons.foreach_set("loop_start", np.arange(nf, dtype=np.int32) * 4); [me.materials.append(m) for m in mats]; me.polygons.foreach_set("material_index", np.array(s.m, np.int32))
        me.uv_layers.new(name="UVMap").data.foreach_set("uv", np.array(s.t, np.float32).ravel()); a = me.attributes.new("teinte", 'FLOAT_COLOR', 'FACE'); a.data.foreach_set("color", np.hstack([np.array(s.c, np.float32), np.ones((nf, 1), np.float32)]).ravel()); a = me.attributes.new("force", 'FLOAT', 'FACE'); a.data.foreach_set("value", np.array(s.k, np.float32)); me.update(calc_edges=True); me.validate(); o = bpy.data.objects.new(nom, me)
        if lier: bpy.context.scene.collection.objects.link(o)
        return o
