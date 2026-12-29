# Photos de produit pour les ecrans publicitaires : python pubs.py <modele> <sortie> <az> <el> <fond r,g,b> <lumiere r,g,b> [largeur] [decx]
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from chemins import RACINE
import bpy, bmesh, math, numpy as np
from mathutils import Vector, Matrix
mod, out, az, el, fond, lum, *opt = sys.argv[1:]; L = int(opt[0]) if opt else 640; decx = float(opt[1]) if len(opt) > 1 else 0; Z = Vector((0, 0, 1)); rad = math.radians
bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; f = f"{RACINE}assets/ph/{mod}/{mod}_2k.blend"
def ajoute(nom, donnee): o = bpy.data.objects.new(nom, donnee); s.collection.objects.link(o); return o
# modele : toutes ses pieces, centrees et posees au sol
with bpy.data.libraries.load(f) as (a, b): b.objects = a.objects
P = [o for o in b.objects if o and o.type == 'MESH']; [s.collection.objects.link(o) for o in P]; bpy.context.view_layer.update(); C = np.array([o.matrix_world @ v.co for o in P for v in o.data.vertices]); lo, hi = C.min(0), C.max(0); dim = hi - lo; R = max(dim); T = Matrix.Translation((-(lo[0] + hi[0]) / 2, -(lo[1] + hi[1]) / 2, -lo[2])); print("dim", dim.round(3))
for o, m in [(o, o.matrix_world.copy()) for o in P]: o.parent = None; o.matrix_world = T @ m
# fond incurve
pr = [(6, 0), (-2.0, 0)] + [(-2.0 - 1.2 * math.sin(a), 1.2 - 1.2 * math.cos(a)) for a in np.linspace(0, math.pi / 2, 14)[1:]] + [(-3.2, 9)]; a = rad(float(az)); d = Vector((math.cos(a), math.sin(a), 0)); g = Vector((-d.y, d.x, 0)); bm = bmesh.new(); V = [[bm.verts.new((d * x + g * y) * R + Z * z * R) for x, z in pr] for y in (-14, 14)]; [bm.faces.new((V[0][i], V[0][i + 1], V[1][i + 1], V[1][i])) for i in range(len(pr) - 1)]
me = bpy.data.meshes.new("fond"); bm.to_mesh(me); bm.free(); me.shade_smooth(); m = bpy.data.materials.new("fond"); m.use_nodes = True; n = m.node_tree.nodes["Principled BSDF"]; n.inputs['Base Color'].default_value = (*[float(x) for x in fond.split(",")], 1); n.inputs['Roughness'].default_value = .45; me.materials.append(m); ajoute("fond", me)
def lampe(p, W, t, col): l = bpy.data.lights.new("a", 'AREA'); l.energy = W * R * R; l.color = col; l.size = t * R; q = (d * p[0] + g * p[1] + Z * p[2]) * R; o = ajoute("a", l); o.location = q; o.rotation_euler = (Z * R * .35 - q).to_track_quat('-Z', 'Y').to_euler(); o.visible_camera = False
c = [float(x) for x in lum.split(",")]; lampe((1.4, -2.6, 2.2), 60, 1.6, (1, .95, .9)); lampe((-.6, 2.6, 1.6), 110, 1.0, c); lampe((2.5, 1.5, .8), 14, 2.5, (.8, .9, 1)); lampe((-1.4, -1.5, 3), 60, 1.2, c)
cam = ajoute("cam", bpy.data.cameras.new("cam")); s.camera = cam; e = rad(float(el)); v = d * math.cos(e) + Z * math.sin(e); cam.location = v * R * 3.5 + Z * dim[2] * .5; cam.rotation_euler = (-v).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = 70; cam.data.shift_x = decx
s.render.engine = 'CYCLES'; s.cycles.samples = 40; s.cycles.use_denoising = True; s.cycles.max_bounces = 5; s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - High Contrast'; s.render.resolution_x = L; s.render.resolution_y = L * 9 // 16; s.render.image_settings.file_format = 'JPEG'; s.render.image_settings.quality = 95; s.render.filepath = out; bpy.ops.render.render(write_still=True)
