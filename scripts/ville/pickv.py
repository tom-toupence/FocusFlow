# Points 3D sous des pixels de la vue finale : python pickv.py scene.blend L px,py ...
import bpy, sys, math
from mathutils import Vector
bpy.ops.wm.open_mainfile(filepath=sys.argv[1]); s = bpy.context.scene; L = float(sys.argv[2]); H = L * 9 / 16; 
for n in ("brume",): bpy.data.objects[n].hide_viewport = True
bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); c = s.camera; M = c.matrix_world; k = c.data.lens / 36 * L
for p in sys.argv[3:]:
    x, y = [float(v) for v in p.split(",")]; d = (M.to_3x3() @ Vector((x - L / 2, H / 2 - y, -k))).normalized(); ok, h, n, i, o, _ = s.ray_cast(dg, M.translation, d); print(p, "->", o.name if o else None, [round(v, 2) for v in h], "n", [round(v, 2) for v in n], "d", round((h - M.translation).length, 1))
