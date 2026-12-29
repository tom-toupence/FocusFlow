# Arriere-plan : quartier reel (donnees PLATEAU), tours et skyline : python prep_fond.py sortie.blend
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from prep_ville import *
from matieres import uni
bpy.ops.wm.read_factory_settings(use_empty=True); G_ = []
def grille(g, W, H, lu=(.12, .88), lz=(.22, .78)):
    """masque de fenetres procedural sur les faces verticales"""
    ge = g.n('NewGeometry'); tc = g.n('TexCoord'); x, y, z = g.xyz(tc.outputs['Object']); vt = g.n('VectorTransform', vector_type='NORMAL', convert_from='WORLD', convert_to='OBJECT'); g.t.links.new(ge.outputs['True Normal'], vt.inputs[0]); nx, ny, nz = g.xyz(vt.outputs[0]); ln = g.mx(g.m('SQRT', nx * nx + ny * ny), .001); u = (x * -(ny / ln) + y * (nx / ln)); a, b = g.fr(u / W), g.fr(z / H); return (a > lu[0]) * (a < lu[1]) * (b > lz[0]) * (b < lz[1]) * (g.ab(nz) < .2) * (z > 1.)
def nocturne(m, W=3., H=3.6, p=.4, chaud=.35, f=1., sombre=.6, lu=(.12, .88), lz=(.22, .78), ilot=True):
    """transforme un materiau de jour en facade de nuit"""
    t = m.node_tree; g = G(t); b = next((n for n in t.nodes if n.type == 'BSDF_PRINCIPLED'), None)
    if not b: return
    i = b.inputs['Base Color']; c = i.links[0].from_socket if i.links else tuple(i.default_value); ge = g.n('NewGeometry'); r = X(g, ge.outputs['Random Per Island']) if ilot else X(g, g.n('ObjectInfo').outputs['Random']); hs = g.n('HueSaturation'); hs.inputs['Saturation'].default_value = .7; hs.inputs['Value'].default_value = sombre; g.lie(hs.inputs['Color'], c)
    for l in list(i.links): t.links.remove(l)
    t.links.new(hs.outputs[0], i); m_ = grille(g, W, H, lu, lz); n = noeud(g, Etage=H, Base=0, Largeur=W * 1.0, Profondeur=6., Allume=p * (.35 + 1.3 * g.fr(r * 7.7)), Chaud=chaud * (.3 + 1.4 * r), Force=f, Graine=r * 97)
    for l in list(b.inputs['Emission Color'].links): t.links.remove(l)
    t.links.new(g.mix(1., n.outputs[0], g.gris(m_), 'MULTIPLY'), b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = 1; g.lie(b.inputs['Roughness'], .7 - .6 * m_); b.inputs['Metallic'].default_value = 0; m.cycles.emission_sampling = 'NONE'
def batiments(me):
    """un tirage par immeuble (murs relies entre eux), lu par la facade : graine, type, taux d'allumage, largeur"""
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    lit = lambda q, c, n, t: (lambda a: (q.foreach_get(c, a), a)[1])(np.empty(n, t)); nf = len(me.polygons); co = lit(me.vertices, "co", len(me.vertices) * 3, np.float32).reshape(-1, 3); lv = lit(me.loops, "vertex_index", len(me.loops), np.int32); ls = lit(me.polygons, "loop_start", nf, np.int32); lt = lit(me.polygons, "loop_total", nf, np.int32); no = lit(me.polygons, "normal", nf * 3, np.float32).reshape(-1, 3)
    _, inv = np.unique(np.round(co / .05).astype(np.int64), axis=0, return_inverse=True); v = inv.ravel()[lv]; fv = np.repeat(np.arange(nf), lt); k = (np.abs(no[:, 2]) < .3)[fv]; n = v.max() + 1; nc, lab = connected_components(coo_matrix((np.ones(k.sum()), (v[ls][fv][k], v[k])), shape=(n, n)), directed=False); lf = lab[v[ls]]
    z = co[lv, 2]; h = np.zeros(nc); np.maximum.at(h, lf[fv][k], z[k]); r = np.random.default_rng(5).random((nc, 4)); q = r[:, 1]; r[:, 1] = np.where(h > 28, np.where(q < .5, 0, .5), np.where(h > 14, np.where(q < .3, 0, np.where(q < .8, .5, 1)), np.where(q < .3, .5, 1))); a = me.attributes.new("imm", 'FLOAT_COLOR', 'FACE'); a.data.foreach_set("color", r[lf].astype(np.float32).ravel()); print("immeubles", len(np.unique(lf[np.abs(no[:, 2]) < .3])))
def quartier(m):
    """facade de nuit selon l'immeuble : bureaux a bandes vitrees, logements a coursives et balcons, petits immeubles"""
    t = m.node_tree; g = G(t); b = next((n for n in t.nodes if n.type == 'BSDF_PRINCIPLED'), None)
    if not b: return
    i = b.inputs['Base Color']; c0 = i.links[0].from_socket if i.links else tuple(i.default_value); [t.links.remove(l) for l in list(i.links) + list(b.inputs['Emission Color'].links)]; hs = g.n('HueSaturation'); hs.inputs['Saturation'].default_value = .7; hs.inputs['Value'].default_value = .6; g.lie(hs.inputs['Color'], c0); t.links.new(hs.outputs[0], i)
    at = g.n('Attribute', attribute_name="imm"); sc = g.n('SeparateColor'); t.links.new(at.outputs['Color'], sc.inputs[0]); r, ty, al = [X(g, o) for o in sc.outputs]; la = X(g, at.outputs['Alpha']); ge = g.n('NewGeometry'); tc = g.n('TexCoord'); x, y, z = g.xyz(tc.outputs['Object']); vt = g.n('VectorTransform', vector_type='NORMAL', convert_from='WORLD', convert_to='OBJECT'); t.links.new(ge.outputs['True Normal'], vt.inputs[0]); nx, ny, nz = g.xyz(vt.outputs[0]); ln = g.mx(g.m('SQRT', nx * nx + ny * ny), .001); u = y * (nx / ln) - x * (ny / ln)
    bu = ty < .25; pe = ty > .75; lo = 1 - bu - pe; cour = lo * ((nx * .8 + ny * .6 + r - .5) > 0); H = bu * 3.9 + lo * 3.0 + pe * 3.3; W = (bu * 1.7 + lo * 3.2 + pe * 2.7) * (.85 + .35 * la); a, c = g.fr(u / W), g.fr(z / H); mur = (g.ab(nz) < .2) * (z > 1.)
    fen = bu * (a > .04) * (a < .96) * (c > .30) * (c < .80) + (lo - cour) * (a > .12) * (a < .88) * (c > .34) * (c < .80) + pe * (a > .25) * (a < .75) * (c > .30) * (c < .74); n = noeud(g, Etage=H, Base=0, Largeur=W * (1 + 5 * bu), Profondeur=6., Allume=(bu * .30 + lo * .36 + pe * .36) * (.3 + 1.4 * al), Chaud=bu * .10 + lo * .85 + pe * .5, Force=1.15, Graine=r * 97)
    du, dz = (g.fr(u / 6.4) - .5) * 6.4, (c - .78) * 3.; d2 = du * du + dz * dz; tl = g.mix(r > .45, (.76, .92, 1, 1), (1, .78, .50, 1)); po = cour * mur * ((d2 < .10) * 7 + (c > .36) * (c < .95) * g.m('EXPONENT', d2 * -.8) * .55)          # une lampe par porte, la coursive en recoit la lumiere
    e = g.mix(1., g.mix(1., n.outputs[0], g.gris(fen * mur), 'MULTIPLY'), g.mix(1., tl, g.gris(po), 'MULTIPLY'), 'ADD'); g.lie(b.inputs['Emission Color'], e); b.inputs['Emission Strength'].default_value = 1; g.lie(b.inputs['Roughness'], .7 - .6 * fen * mur); b.inputs['Metallic'].default_value = 0; m.cycles.emission_sampling = 'NONE'
def fin(o, nom): o.name = o.data.name = nom; bpy.context.view_layer.update(); G_.append(o); print(nom, [round(d, 1) for d in o.dimensions], len(o.data.polygons), len(o.data.materials), flush=True)
import collections
bpy.ops.import_scene.gltf(filepath=f"{SK}384d3605_gltf/scene.gltf"); bpy.context.view_layer.update(); Hs = {}
for o in bpy.data.objects:
    if o.type == 'MESH': z = [(o.matrix_world @ Vector(v)).z * 150 for v in o.bound_box]; Hs[o.name] = (min(z), max(z), len(o.data.polygons))
base = min(v[0] for v in Hs.values()); HAUTS = {n for n, v in Hs.items() if v[1] - base > 105}; print("retires", len(HAUTS), sorted((round(Hs[n][0] - base), round(Hs[n][1] - base)) for n in HAUTS)[-8:]); [bpy.data.objects.remove(o) for o in list(bpy.data.objects)]
def reduire(px):
    for i in bpy.data.images:
        if i.size[0] and max(i.size) > px: k = px / max(i.size); i.scale(max(1, int(i.size[0] * k)), max(1, int(i.size[1] * k))); i.pack()
o = joint("384d3605", "plateau", 150, filtre=lambda o: o.name.split('.')[0] not in HAUTS)[0]; batiments(o.data); [quartier(m) for m in o.data.materials]; fin(o, "plateau")
for k, nom, ech in (("b0035b87", "sky_a", 1), ("9f0343af", "sky_b", 1)): fin(joint(k, nom, ech, filtre=lambda o: not any("FLARE" in m.name.upper() for m in o.data.materials))[0], nom)
reduire(2048); bpy.data.libraries.write(sys.argv[1], set(G_), fake_user=True); print("ecrit", len(G_))
