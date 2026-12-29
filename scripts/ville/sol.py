# Sol de la ville : chaussee mouillee, trottoirs, passages, marquages, bandes podotactiles
from matieres import *; from maille import *; import bmesh, random
def asphalte(nom="S_asphalte"):
    m, t, g = neuf(nom); tc = g.n('TexCoord'); mp = g.n('Mapping'); t.links.new(tc.outputs['Object'], mp.inputs[0]); mp.inputs['Scale'].default_value = (.22,) * 3; c = g.n('TexImage', image=_im("asphalt_02")); t.links.new(mp.outputs[0], c.inputs[0])
    def bruit(e, d=5, s=(1, 1, 1), r=.55): q = g.n('Mapping'); t.links.new(tc.outputs['Object'], q.inputs[0]); q.inputs['Scale'].default_value = s; n = g.n('TexNoise'); n.inputs['Scale'].default_value = e; n.inputs['Detail'].default_value = d; n.inputs['Roughness'].default_value = r; t.links.new(q.outputs[0], n.inputs['Vector']); return X(g, n.outputs[0])
    tr = bruit(.9, 6, (1, .06, 1)); ta = bruit(.09, 5); fl = bruit(.17, 7, (1, .55, 1), .62); fi = bruit(2.3, 4)              # trainees de roues, taches, flaques, grain
    x, y, z = g.xyz(tc.outputs['Object']); br = g.n('TexBrick'); br.offset = .37; br.inputs['Color1'].default_value = (.82, .82, .82, 1); br.inputs['Color2'].default_value = (1.12, 1.12, 1.12, 1); br.inputs['Mortar'].default_value = (.55, .55, .55, 1); br.inputs['Scale'].default_value = 1; br.inputs['Mortar Size'].default_value = .012; br.inputs['Brick Width'].default_value = 3.4; br.inputs['Row Height'].default_value = 17.; g.lie(br.inputs['Vector'], g.vec(y, x)); br.inputs['Brick Width'].default_value = 21.; br.inputs['Row Height'].default_value = 3.6   # reprises d'enrobe
    fl2 = bruit(1.1, 12, (1, .22, 1), .80); flq = g.liss(fl2 + (tr - .5) * .55 + (ta - .5) * .45, .34, .74); s = g.liss(tr, .35, .65, .75, 1.15) * g.liss(ta, .3, .7, .7, 1.2); col = g.mix(1., c.outputs[0], (.21, .215, .235, 1), 'MULTIPLY'); col = g.mix(1., col, br.outputs[0], 'MULTIPLY'); col = g.mix(1., col, g.gris(s * (1 - .30 * flq)), 'MULTIPLY')
    b = g.n('BsdfPrincipled'); t.links.new(col, b.inputs['Base Color']); g.lie(b.inputs['Roughness'], g.mx(.05, g.sel(flq, .07, .33) + .14 * (fi - .5))); b.inputs['Specular IOR Level'].default_value = .72
    bu = g.n('Bump'); bu.inputs['Strength'].default_value = .30; bu.inputs['Distance'].default_value = .03; g.lie(bu.inputs['Height'], bruit(5.5, 3) * (1 - .65 * flq) + bruit(1.3, 2) * .35 * flq); t.links.new(bu.outputs[0], b.inputs['Normal']); return fin(m, t, g, b)
def _im(k):
    return charge_img(ph(k, "diff"))
def pave(nom, tex, teinte, ech, rug=.33):
    m, t, g = neuf(nom); tc = g.n('TexCoord'); mp = g.n('Mapping'); t.links.new(tc.outputs['Object'], mp.inputs[0]); mp.inputs['Scale'].default_value = (1 / ech,) * 3; c = g.n('TexImage', image=_im(tex)); t.links.new(mp.outputs[0], c.inputs[0]); n = g.n('TexNoise'); n.inputs['Scale'].default_value = .25; n.inputs['Detail'].default_value = 6; t.links.new(tc.outputs['Object'], n.inputs['Vector']); f = g.liss(X(g, n.outputs[0]), .46, .66); n2 = g.n('TexNoise'); n2.inputs['Scale'].default_value = .07; t.links.new(tc.outputs['Object'], n2.inputs['Vector']); col = g.mix(1., g.mix(1., c.outputs[0], (*teinte, 1), 'MULTIPLY'), g.gris((1 - .25 * f) * g.liss(X(g, n2.outputs[0]), .3, .7, .75, 1.15)), 'MULTIPLY'); b = g.n('BsdfPrincipled'); t.links.new(col, b.inputs['Base Color']); g.lie(b.inputs['Roughness'], rug - .20 * f); b.inputs['Specular IOR Level'].default_value = .6; return fin(m, t, g, b)
def peinture(nom, col, usure=.35, rug=.22):
    """peinture routiere usee, mouillee"""
    m, t, g = neuf(nom); tc = g.n('TexCoord'); n = g.n('TexNoise'); n.inputs['Scale'].default_value = 1.6; n.inputs['Detail'].default_value = 9; n.inputs['Roughness'].default_value = .7; t.links.new(tc.outputs['Object'], n.inputs['Vector']); f = g.liss(X(g, n.outputs[0]), .28, .28 + usure, .25, 1); b = g.n('BsdfPrincipled'); t.links.new(g.mix(f, (.035, .036, .04, 1), (*col, 1)), b.inputs['Base Color']); b.inputs['Roughness'].default_value = rug; b.inputs['Specular IOR Level'].default_value = .6; return fin(m, t, g, b)
def dalle(nom, poly, z, mats, h=.15, z0=0.):
    """dalle de trottoir a bordure : poly dans le sens direct"""
    bm = bmesh.new(); H = [bm.verts.new((x, y, z)) for x, y in poly]; B = [bm.verts.new((x, y, z0)) for x, y in poly]; f = bm.faces.new(H); f.material_index = 0; n = len(poly)
    for i in range(n): q = bm.faces.new((B[i], B[(i + 1) % n], H[(i + 1) % n], H[i])); q.material_index = 1
    r = bmesh.ops.inset_region(bm, faces=[f], thickness=.18, use_even_offset=True); [setattr(q, "material_index", 1) for q in r["faces"]]; me = bpy.data.meshes.new(nom); bm.to_mesh(me); bm.free(); [me.materials.append(m) for m in mats]; o = bpy.data.objects.new(nom, me); bpy.context.scene.collection.objects.link(o); return o
def rond(x0, y0, x1, y1, r=(1, 1, 1, 1), n=8):
    """rectangle a coins arrondis : rayons sud-ouest, sud-est, nord-est, nord-ouest"""
    P = []
    for (cx, cy, a), q in zip(((x0, y0, 180), (x1, y0, 270), (x1, y1, 0), (x0, y1, 90)), r):
        sx, sy = (1 if cx == x0 else -1), (1 if cy == y0 else -1); q = max(q, .01); P += [(cx + sx * q + q * math.cos(math.radians(a + 90 * i / n)), cy + sy * q + q * math.sin(math.radians(a + 90 * i / n))) for i in range(n + 1)] if q > .05 else [(cx, cy)]
    return P
class Marq(Maille):
    Z = .012
    def r(s, x0, y0, x1, y1, m=0, z=None): z = s.Z if z is None else z; s.q((x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z), m)
    def ligne(s, a, b, l=.15, m=0, tiret=0, vide=0, z=None):
        z = s.Z if z is None else z; L = math.dist(a, b); d = ((b[0] - a[0]) / L, (b[1] - a[1]) / L); n = (-d[1] * l / 2, d[0] * l / 2); u = 0; tiret = tiret or L
        while u < L - .05: v = min(L, u + tiret); p, q = [(a[0] + d[0] * w, a[1] + d[1] * w) for w in (u, v)]; s.q((p[0] - n[0], p[1] - n[1], z), (p[0] + n[0], p[1] + n[1], z), (q[0] + n[0], q[1] + n[1], z), (q[0] - n[0], q[1] - n[1], z), m); u = v + vide if vide else L
    def zebra(s, a, b, larg, bande=.45, vide=.45):
        """passage pieton de a vers b (axe de marche), bandes dans le sens des voitures"""
        L = math.dist(a, b); d = ((b[0] - a[0]) / L, (b[1] - a[1]) / L); n = (-d[1], d[0]); u = .3
        while u < L - bande: p = [(a[0] + d[0] * (u + bande / 2) + n[0] * w, a[1] + d[1] * (u + bande / 2) + n[1] * w) for w in (-larg / 2, larg / 2)]; s.ligne(p[0], p[1], bande); u += bande + vide
    def diagonale(s, a, b, larg, bande=.45, vide=.45, z=None):
        """passage en diagonale : bandes paralleles a l'avenue, communes aux deux diagonales"""
        z = s.Z if z is None else z; p = (b[1] - a[1]) / (b[0] - a[0]); h = larg / 2 * math.hypot(1, p); x = a[0]
        while x < b[0] - bande / 2: y0, y1 = [a[1] + (u - a[0]) * p for u in (x, x + bande)]; s.q((x, y0 - h, z), (x + bande, y1 - h, z), (x + bande, y1 + h, z), (x, y0 + h, z), 0); x += bande + vide
    def fleche(s, x, y, a, tourne=0, k=1.):
        """fleche au sol dirigee selon l'angle a"""
        c, i = math.cos(a), math.sin(a); P = lambda u, v: (x + (u * c - v * i) * k, y + (u * i + v * c) * k, s.Z)
        if not tourne: s.q(P(0, -.09), P(3.4, -.09), P(3.4, .09), P(0, .09), 0); s.q(P(3.2, -.45), P(5, 0), P(5, 0), P(3.2, .45), 0)
        else: q = tourne; s.q(P(0, -.09), P(3., -.09), P(3., .09), P(0, .09), 0); s.q(P(2.6, 0), P(3., 0), P(3.3, q * .7), P(2.9, q * .7), 0); s.q(P(2.3, q * .7), P(3.9, q * .7), P(3.1, q * 1.7), P(3.1, q * 1.7), 0)
def texte(nom, txt, x, y, a, h, etire, mat, police):
    """texte peint au sol, etire dans le sens de la marche"""
    c = bpy.data.curves.new(nom, 'FONT'); c.body = txt; c.font = bpy.data.fonts.load(police, check_existing=True); c.align_x = 'CENTER'; c.align_y = 'CENTER'; c.size = h; c.resolution_u = 2; o = bpy.data.objects.new(nom, c); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); me.transform(Matrix.Translation((x, y, Marq.Z + .002)) @ Matrix.Rotation(a - math.pi / 2, 4, 'Z') @ Matrix.Diagonal((1, etire, 1, 1))); me.materials.clear(); me.materials.append(mat); o = bpy.data.objects.new(nom, me); bpy.context.scene.collection.objects.link(o); return o
from mathutils import Matrix
