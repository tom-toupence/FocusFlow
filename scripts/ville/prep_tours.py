# Normalise un batiment glTF en bibliotheque : python prep_tours.py sortie.blend prefixe:nom:echelle ...
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from chemins import *
import bpy, sys
from mathutils import Vector, Matrix
SK = RACINE + "assets/sk/"; out, *defs = sys.argv[1:]; garde = []
bpy.ops.wm.read_factory_settings(use_empty=True)
for d in defs:
    k, nom, ech = d.split(":"); avant = set(bpy.data.objects); m0 = set(bpy.data.materials); bpy.ops.import_scene.gltf(filepath=f"{SK}{k}_gltf/scene.gltf"); bpy.context.view_layer.update(); new = [o for o in bpy.data.objects if o not in avant]; ms = [o for o in new if o.type == 'MESH']
    for o in ms:
        me = o.data.copy() if o.data.users > 1 else o.data; o.data = me; mw = o.matrix_world.copy(); o.parent = None; o.matrix_world = Matrix(); me.transform(mw)
        if mw.determinant() < 0: me.flip_normals()
        for md in list(o.modifiers): o.modifiers.remove(md)
    if len(ms) > 1:
        with bpy.context.temp_override(active_object=ms[0], selected_editable_objects=ms, selected_objects=ms): bpy.ops.object.join()
    o = ms[0]; me = o.data; o.name = me.name = nom; c = [o.matrix_world @ Vector(v) for v in o.bound_box]; lo = Vector([min(p[i] for p in c) for i in range(3)]); hi = Vector([max(p[i] for p in c) for i in range(3)])
    me.transform(Matrix.Scale(float(ech), 4) @ Matrix.Translation(-Vector(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, lo.z))))
    for m in set(bpy.data.materials) - m0: m.name = f"{nom}.{m.name}"
    for q in new:
        try:
            if q != o: bpy.data.objects.remove(q)
        except ReferenceError: pass
    garde.append(o); bpy.context.view_layer.update(); print(nom, "|", [round(x, 2) for x in o.dimensions], "| faces", len(me.polygons), "| mats", [m.name for m in me.materials][:12], flush=True)
bpy.ops.file.pack_all(); bpy.data.libraries.write(out, set(garde), fake_user=True, compress=False)
