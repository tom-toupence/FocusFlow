# Normalise les modeles Sketchfab : un objet par modele, metres, pose au sol, avant vers +X. python prep_props.py sortie.blend cle...
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from chemins import *
import bpy, sys, math
from mathutils import Vector, Matrix
SK = RACINE + "assets/sk/"
# prefixe : (nom, longueur reelle, axe mesure, rotation z en degres, filtre d'objets)
D = {
 "3ef45274": ("taxi", 4.695, "y", 90, None), "138a753d": ("berline", 4.895, "y", None, None),
 "47685551": ("distrib_a", 1.86, "z", 90, None), "7602bef4": ("distrib_b", 1.83, "z", 90, None),
 "5bc2755d": ("ens_cube", .62, "z", 0, None), "66a9f233": ("ens_verticale", 3.4, "z", 0, None), "5849c107": ("ens_neon", 2.6, "z", 0, None),
 "f3dc37ce": ("poteau", 9.6, "z", 0, None),
 "da650792": ("velo", 1.78, "x", 0, None),
 "61f49ec9": ("feu", 7.0, "z", 0, lambda o, lo, hi: hi[0] < 4 and lo[0] > -4 and hi[2] > 1 and "Road" not in str([m.name for m in o.data.materials])),
}
out, *keys = sys.argv[1:]; garde = []
bpy.ops.wm.read_factory_settings(use_empty=True)
for k in keys:
    nom, L, ax, rz, filt = D[k]; avant = set(bpy.data.objects); mats0 = set(bpy.data.materials)
    bpy.ops.import_scene.gltf(filepath=f"{SK}{k}_gltf/scene.gltf"); bpy.context.view_layer.update(); new = [o for o in bpy.data.objects if o not in avant]; ms = []
    for o in new:
        if o.type != 'MESH': continue
        w = [o.matrix_world @ Vector(c) for c in o.bound_box]; lo = [min(p[i] for p in w) for i in range(3)]; hi = [max(p[i] for p in w) for i in range(3)]
        if filt is None or filt(o, lo, hi): ms.append(o)
    if k == "138a753d": rz = 90
    for o in ms:
        me = o.data.copy() if o.data.users > 1 else o.data; o.data = me; mw = o.matrix_world.copy(); o.parent = None; o.matrix_world = Matrix(); me.transform(mw); 
        if mw.determinant() < 0: me.flip_normals()
        for md in list(o.modifiers): o.modifiers.remove(md)
    with bpy.context.temp_override(active_object=ms[0], selected_editable_objects=ms, selected_objects=ms): bpy.ops.object.join()
    o = ms[0]; me = o.data; o.name = me.name = nom; me.transform(Matrix.Rotation(math.radians(rz), 4, 'Z'))
    c = [v.co for v in me.vertices]; lo = Vector([min(p[i] for p in c) for i in range(3)]); hi = Vector([max(p[i] for p in c) for i in range(3)]); d0 = {"x": 0, "y": 0, "z": 2}[ax]; ech = L / (hi - lo)[d0]
    me.transform(Matrix.Scale(ech, 4) @ Matrix.Translation(-Vector(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, lo.z))))
    for m in set(bpy.data.materials) - mats0: m.name = f"{nom}.{m.name}"
    for q in new:
        try:
            if q != o: bpy.data.objects.remove(q)
        except ReferenceError: pass
    garde.append(o); bpy.context.view_layer.update(); print(nom, "|", [round(x, 2) for x in o.dimensions], "| faces", len(me.polygons), "| mats", len(me.materials), "| echelle", round(ech, 4), flush=True)
bpy.ops.file.pack_all(); bpy.data.libraries.write(out, set(garde), fake_user=True, compress=False)
