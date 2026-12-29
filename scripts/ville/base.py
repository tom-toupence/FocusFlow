# Outils communs : reperes de la rue, chargement des modeles, matieres, caissons lumineux
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from chemins import *
import bpy, bmesh, math, random, os, sys, glob
import numpy as np
from mathutils import Vector, Matrix
R_ = RACINE; V_ = R_ + "ville/"; ENS = V_ + "ens/"; PH = R_ + "assets/ph/"
rad = math.radians; Z = Vector((0, 0, 1))
S = Vector((math.cos(rad(-28)), math.sin(rad(-28)), 0)); T = Vector((-S.y, S.x, 0)); O = Vector((0, -1.9, 0))              # petite rue : S vers le fond, T vers la gauche
U = Vector((math.cos(rad(-64)), math.sin(rad(-64)), 0)); W = Vector((-U.y, U.x, 0))                                       # viaduc : U le long, W en profondeur
def st(s, t, z=0): return O + S * s + T * t + Z * z
def uw(u, w, z=0): return U * u + W * w + Z * z
def scene(): return bpy.context.scene
LIB = {}
def lib(f, *noms):
    with bpy.data.libraries.load(V_ + f) as (a, b): b.objects = [n for n in a.objects if not noms or n in noms]
    for o in b.objects: LIB[o.name] = o
    return [o.name for o in b.objects]
def pose(nom, p, rz=0, ech=1, groupe=None, nouveau=None, rx=0):
    q = bpy.data.objects.new(nouveau or nom, LIB[nom].data); q.location = p; q.rotation_euler = (rx, 0, rad(rz)); q.scale = (ech,) * 3 if not hasattr(ech, "__len__") else ech; scene().collection.objects.link(q)
    if groupe: q.lightgroup = groupe
    return q
def image(p, nc=False):
    im = bpy.data.images.load(p, check_existing=True)
    if nc: im.colorspace_settings.name = 'Non-Color'
    return im
class N:
    """petit assistant de noeuds"""
    def __init__(s, nom): s.m = bpy.data.materials.get(nom) or bpy.data.materials.new(nom); s.m.use_nodes = True; s.t = s.m.node_tree; s.t.nodes.clear(); s.out = s.n('OutputMaterial')
    def n(s, k, **kw):
        q = s.t.nodes.new('ShaderNode' + k)
        for a, v in kw.items():
            if a.startswith("i_"): 
                key = a[2:].replace("_", " "); key = int(key) if key.isdigit() else key; s.met(q, key, v)
            else: setattr(q, a, v)
        return q
    def met(s, q, key, v):
        i = q.inputs[key]
        if hasattr(v, "bl_idname") and hasattr(v, "outputs"): v = v.outputs[0]
        if hasattr(v, "is_output"): s.t.links.new(v, i)
        else: i.default_value = v
    def math(s, op, a, b=0, c=0, clamp=False): q = s.n('Math', operation=op, use_clamp=clamp); [s.met(q, i, v) for i, v in enumerate((a, b, c))]; return q.outputs[0]
    def rampe(s, x, a, b, y0=0, y1=1): q = s.n('MapRange', interpolation_type='SMOOTHSTEP'); [s.met(q, i, v) for i, v in enumerate((x, a, b, y0, y1))]; return q.outputs[0]
    def mix(s, f, a, b, mode='MIX'): q = s.n('Mix', data_type='RGBA', blend_type=mode); s.met(q, 0, f); s.met(q, 6, a); s.met(q, 7, b); return q.outputs[2]
    def img(s, p, vec=None, nc=False, ext='REPEAT'): 
        q = s.n('TexImage', image=image(p, nc) if isinstance(p, str) else p, extension=ext)
        if vec is not None: s.met(q, 0, vec)
        return q
    def bruit(s, vec, ech, det=3, rug=.55): q = s.n('TexNoise'); s.met(q, "Vector", vec); s.met(q, "Scale", ech); s.met(q, "Detail", det); s.met(q, "Roughness", rug); return q.outputs[0]
    def fin(s, sh): s.t.links.new(sh.outputs[0] if hasattr(sh, "outputs") else sh, s.out.inputs[0]); return s.m
def uni(nom, col, rug=.5, met=0, coat=0):
    if nom in bpy.data.materials: return bpy.data.materials[nom]
    k = N(nom); return k.fin(k.n('BsdfPrincipled', i_Base_Color=(*col, 1), i_Roughness=rug, i_Metallic=met, i_Coat_Weight=coat))
def emis(nom, col, f):
    if nom in bpy.data.materials: return bpy.data.materials[nom]
    k = N(nom); return k.fin(k.n('Emission', i_Color=(*col, 1), i_Strength=f))
def mat_ens(img, force, rug=.16, albedo=.35):
    """face d'enseigne : plexiglas eclaire de l'interieur, mouille"""
    nom = f"E_{os.path.basename(img)[:-4]}_{force:g}"
    if nom in bpy.data.materials: return bpy.data.materials[nom]
    k = N(nom); t = k.img(img, ext='EXTEND'); b = k.n('BsdfPrincipled', i_Roughness=rug, i_Emission_Strength=force); k.met(b, "Base Color", k.mix(1.0, t.outputs[0], (albedo,) * 3 + (1,), 'MULTIPLY')); k.met(b, "Emission Color", t.outputs[0]); return k.fin(b)
def objet(nom, bm, mats, groupe=None, lisse=False):
    me = bpy.data.meshes.new(nom); bm.to_mesh(me); bm.free(); [me.materials.append(m) for m in mats]; o = bpy.data.objects.new(nom, me); scene().collection.objects.link(o)
    if lisse: me.shade_smooth()
    if groupe: o.lightgroup = groupe
    return o
def caisson(nom, P0, P1, z0, z1, prof, img, force, groupe, double=False, cadre=(.05, .05, .055), bord=.035, tranche=None):
    """enseigne lumineuse : cadre metallique, face en retrait. P0 -> P1 = gauche -> droite vu de la rue"""
    P0, P1 = Vector((*P0[:2], 0)), Vector((*P1[:2], 0)); d = (P1 - P0).normalized(); n = d.cross(Z); L = (P1 - P0).length; H = z1 - z0; bm = bmesh.new(); uv = bm.loops.layers.uv.new("UVMap"); q = lambda x, y, z: P0 + d * x + n * y + Z * (z0 + z); r = .012
    def face(pts, m, uvs=None):
        f = bm.faces.new([bm.verts.new(p) for p in pts]); f.material_index = m
        if uvs: [setattr(l[uv], "uv", w) for l, w in zip(f.loops, uvs)]
        return f
    def cote(y, sens):       # face avant (sens 1) ou arriere (sens -1)
        c = lambda x, z, dy=0: q(x, y + dy * sens, z); A = [(0, 0), (L, 0), (L, H), (0, H)]; B = [(bord, bord), (L - bord, bord), (L - bord, H - bord), (bord, H - bord)]
        for i in range(4):
            j = (i + 1) % 4; face([c(*A[i]), c(*A[j]), c(*B[j]), c(*B[i])][::sens], 0); face([c(*B[i]), c(*B[j]), c(*B[j], -r), c(*B[i], -r)][::sens], 0)
        u = [(0, 0), (1, 0), (1, 1), (0, 1)]; u = u if sens > 0 else [(1 - a, b) for a, b in u]; face([c(*p, -r) for p in B][::sens], 1, u[::sens])
    cote(0, 1)
    if double: cote(-prof, -1)
    else: face([q(0, -prof, 0), q(0, -prof, H), q(L, -prof, H), q(L, -prof, 0)], 0)
    for a, b in (((0, 0), (0, H)), ((0, H), (L, H)), ((L, H), (L, 0)), ((L, 0), (0, 0))): face([q(a[0], 0, a[1]), q(a[0], -prof, a[1]), q(b[0], -prof, b[1]), q(b[0], 0, b[1])], 2 if tranche else 0)
    bm.normal_update(); return objet(nom, bm, [uni("cadre_%.2f_%.2f_%.2f" % cadre, cadre, .35, .6), mat_ens(img, force) if isinstance(img, str) else img] + ([tranche] if tranche else []), groupe)
def tube(bm, p, q, r, m=0, seg=8):
    p, q = Vector(p), Vector(q); d = q - p; M = Matrix.Translation(p) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4(); a = [[bm.verts.new(M @ Vector((r * math.cos(2 * math.pi * t / seg), r * math.sin(2 * math.pi * t / seg), z))) for t in range(seg)] for z in (0, d.length)]
    for t in range(seg): f = bm.faces.new((a[0][t], a[0][(t + 1) % seg], a[1][(t + 1) % seg], a[1][t])); f.smooth = True; f.material_index = m
def lampe(nom, p, vers, W_, taille, col, groupe, forme='RECTANGLE', etal=180):
    l = bpy.data.lights.new(nom, 'AREA'); l.energy = W_; l.color = col; l.shape = forme if len(taille) > 1 else 'DISK'; l.size = taille[0]; l.spread = rad(etal)
    if len(taille) > 1: l.size_y = taille[1]
    o = bpy.data.objects.new(nom, l); o.location = p; o.rotation_euler = (Vector(vers) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); scene().collection.objects.link(o); o.lightgroup = groupe; o.visible_camera = False; return o
def ruban(pts, larg, z, cote=1):
    """bande le long d'une polyligne : renvoie les bords gauche et droit"""
    P = [Vector((*p, 0)) for p in pts]; A = []; B = []
    for i, p in enumerate(P):
        d = ((P[min(i + 1, len(P) - 1)] - p).normalized() + (p - P[max(i - 1, 0)]).normalized()).normalized() if 0 < i < len(P) - 1 else (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized(); n = Vector((-d.y, d.x, 0)) * cote; A.append(p + Z * z); B.append(p + n * larg + Z * z)
    return A, B
