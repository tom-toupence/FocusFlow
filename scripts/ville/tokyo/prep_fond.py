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
def fin(o, nom): o.name = o.data.name = nom; bpy.context.view_layer.update(); G_.append(o); print(nom, [round(d, 1) for d in o.dimensions], len(o.data.polygons), len(o.data.materials), flush=True)
import collections
bpy.ops.import_scene.gltf(filepath=f"{SK}384d3605_gltf/scene.gltf"); bpy.context.view_layer.update(); Hs = {}
for o in bpy.data.objects:
    if o.type == 'MESH': z = [(o.matrix_world @ Vector(v)).z * 150 for v in o.bound_box]; Hs[o.name] = (min(z), max(z), len(o.data.polygons))
base = min(v[0] for v in Hs.values()); HAUTS = {n for n, v in Hs.items() if v[1] - base > 105}; print("retires", len(HAUTS), sorted((round(Hs[n][0] - base), round(Hs[n][1] - base)) for n in HAUTS)[-8:]); [bpy.data.objects.remove(o) for o in list(bpy.data.objects)]
def reduire(px):
    for i in bpy.data.images:
        if i.size[0] and max(i.size) > px: k = px / max(i.size); i.scale(max(1, int(i.size[0] * k)), max(1, int(i.size[1] * k))); i.pack()
o = joint("384d3605", "plateau", 150, filtre=lambda o: o.name.split('.')[0] not in HAUTS)[0]; [nocturne(m, 3.0, 3.6, .42, .4, 1.1) for m in o.data.materials]; fin(o, "plateau")
for k, nom, ech in (("b0035b87", "sky_a", 1), ("9f0343af", "sky_b", 1)): fin(joint(k, nom, ech, filtre=lambda o: not any("FLARE" in m.name.upper() for m in o.data.materials))[0], nom)
for k, nom, ech, rz in (("694adf50", "h_bloc", 1, 0), ("c6b0308c", "h_bureau", 100, 0), ("3db1659c", "h_tour", 1, 0)): fin(joint(k, nom, ech, rz)[0], nom)
reduire(2048); bpy.data.libraries.write(sys.argv[1], set(G_), fake_user=True); print("ecrit", len(G_))
