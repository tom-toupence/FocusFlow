# Equipements de toit et mobilier, en metres : python prep_toits.py sortie.blend
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from prep_ville import *
bpy.ops.wm.read_factory_settings(use_empty=True); G_ = []
def fin(L, nom, ratio=None):
    o = L[0]; o.name = o.data.name = nom
    if ratio: md = o.modifiers.new("d", 'DECIMATE'); md.ratio = ratio; dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data = me; me.name = nom
    bpy.context.view_layer.update(); print(nom, [round(d, 2) for d in o.dimensions], len(o.data.polygons), [m.name[-22:] for m in o.data.materials][:5], flush=True); G_.append(o)
A = lambda *t: (lambda o: any(o.name.startswith(x) for x in t))
fin(joint("53535fc3", "cta", 1, filtre=A("HVAC_UnitA")), "cta"); fin(joint("53535fc3", "cta_b", 1, filtre=A("HVAC_UnitB")), "cta_b"); fin(joint("53535fc3", "gaine", 1, filtre=A("HVAC_UnitC")), "gaine"); fin(joint("53535fc3", "tourelle", 1, filtre=A("HVAC_Chimney")), "tourelle")
fin(joint("b287991d", "clim2", 1), "clim2", .25); fin(joint("0bf1acaa", "hvac", .0165, filtre=A("polymsh16_material39")), "hvac"); fin(joint("6dfa32e7", "ventil", .15), "ventil")
fin(joint("2904d92a", "abri", 1), "abri"); fin(joint("49851dc7", "grue", 1), "grue")
for i in bpy.data.images:
    if i.size[0] and max(i.size) > 1024: k = 1024 / max(i.size); i.scale(max(1, int(i.size[0] * k)), max(1, int(i.size[1] * k))); i.pack()
bpy.data.libraries.write(sys.argv[1], set(G_), fake_user=True); print("ecrit", len(G_))
