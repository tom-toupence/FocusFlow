# Chantier, barrieres et arbres : python prep_site.py sortie.blend
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from prep_ville import *
from maille import *; from matieres import uni, mat_mur, neuf
bpy.ops.wm.read_factory_settings(use_empty=True); G_ = []
def fin_(o, nom): o.name = o.data.name = nom; bpy.context.view_layer.update(); print(nom, [round(d, 2) for d in o.dimensions], len(o.data.polygons), flush=True); G_.append(o)
def oter(o, aire):
    """retire le sol fourni avec le modele"""
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_area() > aire], context='FACES'); bm.to_mesh(o.data); bm.free(); v = [w.co.z for w in o.data.vertices]; o.data.transform(Matrix.Translation((0, 0, -min(v))))
o = joint("e4e3b7fd", "bureaux", 1, filtre=lambda o: o.data.materials[0].name.startswith("bina"))[0]; fin_(o, "bureaux")
o = joint("3c4d5058", "pelle", 1.0)[0]; d = max(o.dimensions[:2]); o.data.transform(Matrix.Scale(9.6 / d, 4)); fin_(o, "pelle")
A = lambda *t: (lambda o: any(o.data.materials and o.data.materials[0].name.startswith(x) for x in t))
fin_(joint("a9c9f906", "concert", .024, rz=90, filtre=A("Concert"))[0], "b_foule"); fin_(joint("a9c9f906", "beton", .0145, rz=90, filtre=A("Safety"))[0], "b_beton"); fin_(joint("a9c9f906", "cone", .022, filtre=A("Traffic"))[0], "cone")
fin_(joint("d7b800df", "conteneur", 1, filtre=A("Contener"))[0], "conteneur")
def feuilles(nom, c):
    m, t, g = neuf(nom); b = g.n('BsdfPrincipled'); b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Roughness'].default_value = .35; tr = g.n('BsdfTranslucent'); tr.inputs[0].default_value = (c[0] * 1.6, c[1] * 1.7, c[2], 1); x = g.n('MixShader'); x.inputs[0].default_value = .35; t.links.new(b.outputs[0], x.inputs[1]); t.links.new(tr.outputs[0], x.inputs[2]); o = g.n('OutputMaterial'); t.links.new(x.outputs[0], o.inputs[0]); return m
def arbre(k, nom, copies, ech, coul):
    o = joint(k, nom, ech)[0]; me = o.data; n = len(me.polygons); mi = np.empty(n, np.int32); me.polygons.foreach_get("material_index", mi); cl = np.bincount(mi); f = int(np.argmax(cl)); L = [me]
    for i, m in enumerate(me.materials): me.materials[i] = feuilles("F_" + nom, coul) if i == f else uni("F_tronc", (.09, .07, .055), .6)
    bm = bmesh.new()
    for a, e in copies: q = me.copy(); q.transform(Matrix.Rotation(math.radians(a), 4, 'Z') @ Matrix.Scale(e, 4)); bm.from_mesh(q)
    bm.to_mesh(me); bm.free(); fin_(o, nom)
arbre("68501b63", "zelkova", ((0, 1.), (130, .92)), .95, (.055, .10, .025)); arbre("22e9a2da", "ginkgo", ((0, 1.), (120, .95), (235, .9)), 1.25, (.42, .27, .02))
# palissade de chantier en tole laquee, 12 m
m = Maille(); F = Fr(0, 0, 1, 0)
for i in range(13): m.boite(F, i * .92, i * .92 + .9, -.03, .03, .05, 2.9, 0, "arhgd"); m.boite(F, i * .92 + .28, i * .92 + .34, .03, .05, .05, 2.9, 0, "agd"); m.boite(F, i * .92 + .58, i * .92 + .64, .03, .05, .05, 2.9, 0, "agd")
for z in (.5, 2.3): m.tige((0, .08, z), (12, .08, z), .025, 1)
fin_(m.objet("palissade", [uni("C_tole", (.62, .64, .65), .35, .1, .4), uni("U_mat", (.16, .17, .18), .35, .5)]), "palissade")
for i in bpy.data.images:
    if i.size[0] and max(i.size) > 512: k = (256 if "pelle" in i.name.lower() else 512) / max(i.size); i.scale(max(1, int(i.size[0] * k)), max(1, int(i.size[1] * k))); i.pack()
bpy.data.libraries.write(sys.argv[1], set(G_), fake_user=True); print("ecrit", len(G_))
