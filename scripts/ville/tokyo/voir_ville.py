# Vue de nuit d'une bibliotheque depuis la hauteur de la camera finale : python voir_ville.py sortie.jpg lib.blend[:nom,nom] ... [cle=valeur]
import bpy, sys, math, time; from mathutils import Vector
out, *A = sys.argv[1:]; opt = dict(a.split("=") for a in A if "=" in a); libs = [a for a in A if "=" not in a]; bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; L = []
for l in libs:
    f, _, n = l.partition(":"); n = n.split(",") if n else None
    with bpy.data.libraries.load(f, link=False) as (a, b): b.objects = [x for x in a.objects if not n or x in n]
    L += b.objects
bpy.context.view_layer.update(); R = float(opt.get("rang", 150)); x, y = -R, float(opt.get("y0", 120)); prof = 0; Z = Vector((0, 0, 1))
for o in L:
    s.collection.objects.link(o); bpy.context.view_layer.update(); bb = [Vector(v) for v in o.bound_box]; a = math.radians(float(opt.get("az", 25))); w = [Vector((v.x * math.cos(a) - v.y * math.sin(a), v.x * math.sin(a) + v.y * math.cos(a), v.z)) for v in bb]; lx = max(v.x for v in w) - min(v.x for v in w); ly = max(v.y for v in w) - min(v.y for v in w)
    if x + lx > R * (1 + (y - 120) / 260): x = -R * (1 + (y - 120) / 260); y += prof + 14; prof = 0
    o.rotation_euler = (0, 0, a); o.location = (x - min(v.x for v in w), y - min(v.y for v in w), 0); print("POS", o.name, "dim", [round(q, 1) for q in o.dimensions], "x", round(x), "y", round(y)); x += lx + 9; prof = max(prof, ly)
m = bpy.data.materials.new("sol"); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (.05, .05, .05, 1); b.inputs["Roughness"].default_value = .25
bpy.ops.mesh.primitive_plane_add(size=3000); bpy.context.object.data.materials.append(m)
import random; random.seed(2)
for i in range(60):
    l = bpy.data.lights.new("l", 'AREA'); l.energy = 2600; l.shape = 'DISK'; l.size = 3; l.color = random.choice([(1, .72, .42), (1, .9, .75), (.8, .9, 1), (1, .3, .4), (.3, .7, 1)]); q = bpy.data.objects.new("l", l); q.location = (random.uniform(-R * 1.6, R * 1.6), random.uniform(95, y + 60), 7); q.visible_camera = False; s.collection.objects.link(q)
w = bpy.data.worlds.new("w"); s.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.020, .016, .018, 1)
c = bpy.data.objects.new("c", bpy.data.cameras.new("c")); s.collection.objects.link(c); s.camera = c; c.location = (0, 0, float(opt.get("h", 52))); c.data.lens = float(opt.get("f", 28)); c.data.clip_end = 5000; c.rotation_euler = (math.radians(90 - float(opt.get("inc", 9))), 0, 0)
s.render.engine = 'CYCLES'; s.cycles.samples = int(opt.get("n", 12)); s.cycles.use_denoising = True; s.cycles.max_bounces = 3; s.cycles.sample_clamp_indirect = 3; s.render.resolution_x, s.render.resolution_y = int(opt.get("l", 1280)), int(opt.get("ht", 640)); s.view_settings.view_transform = 'AgX'; s.view_settings.exposure = float(opt.get("exp", .6)); s.render.image_settings.file_format = 'JPEG'; s.render.image_settings.quality = 92; s.render.filepath = out; t = time.time(); bpy.ops.render.render(write_still=True); print("RENDU", round(time.time() - t, 1))
