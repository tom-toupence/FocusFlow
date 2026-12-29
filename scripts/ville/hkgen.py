# Fabrique des immeubles avec le generateur de udayjeet (CC-BY 4.0) : python hkgen.py sortie.blend nom:cle=val,cle=val ...
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from chemins import *
import bpy, sys, os, glob, math, time
A = RACINE + "assets/sk/528a732e_source"; out, *defs = sys.argv[1:]
bpy.ops.wm.open_mainfile(filepath=f"{A}/source/procedural_building.blend"); s = bpy.context.scene
tex = {os.path.basename(p): p for p in glob.glob(A + "/textures/*")}
for im in bpy.data.images:
    b = os.path.basename(im.filepath.replace("\\", "/"))
    if b in tex: im.filepath = tex[b]; im.reload()
    print("img", im.name, im.colorspace_settings.name, im.size[:] if b in tex else "")
o = bpy.data.objects['Cube.001']; o.hide_render = False; m = next(m for m in o.modifiers if m.type == 'NODES' and m.node_group.name == 'build system'); I = m.properties.inputs
K = dict(etages="Input_2", long="Input_3", larg="Input_4", ac="Input_6", toit="Input_7", linge="Input_8", lampes="Input_9", fen="Input_10", ouv="Input_11", rideau="Input_12", ferme="Input_13", auvent="Input_19", sol="Input_15", ens="Input_16", objtoit="Input_17", graine="Input_18", deforme="Input_20", low="Input_21")
base = {k: getattr(I, v).value for k, v in K.items()}; print("defauts", base)
keep = []
for d in defs:
    nom, kv = d.split(":"); t = time.time(); vals = dict(base)
    for e in kv.split(","):
        if e: k, v = e.split("="); vals[k] = type(base[k])(float(v)) if not isinstance(base[k], bool) else v == "1"
    for k, v in vals.items(): getattr(I, K[k]).value = v
    o.update_tag(); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); parts = []
    for inst in dg.object_instances:
        ob = inst.object
        if inst.is_instance and inst.parent and inst.parent.original == o and ob.type == 'MESH' or (not inst.is_instance and ob.original == o):
            me = bpy.data.meshes.new_from_object(ob, preserve_all_data_layers=True, depsgraph=dg)
            if len(me.polygons): me.transform(inst.matrix_world.copy()); parts.append(me)
    obs = []
    for me in parts:
        ob = bpy.data.objects.new(nom, me); s.collection.objects.link(ob); obs.append(ob)
    if len(obs) > 1:
        with bpy.context.temp_override(active_object=obs[0], selected_editable_objects=obs, selected_objects=obs): bpy.ops.object.join()
    ob = obs[0]; ob.name = nom; keep.append(ob); print(nom, "faces", len(ob.data.polygons), "dim", [round(x, 2) for x in ob.dimensions], "bas", round(min(v.co.z for v in ob.data.vertices), 2), "mats", [x.name if x else None for x in ob.data.materials], round(time.time() - t, 1), "s", flush=True)
for ob in keep: ob.data.name = ob.name
bpy.data.libraries.write(out, set(keep), fake_user=True)
