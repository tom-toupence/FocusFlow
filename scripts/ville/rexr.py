# Rendu EXR multicouche (couleur, profondeur, groupes de lumiere) : python rexr.py scene.blend sortie.exr largeur echantillons brume [cle=valeur...]
import bpy, sys, math, time
src, out, L, n, brume, *opt = sys.argv[1:]; bpy.ops.wm.open_mainfile(filepath=src); s = bpy.context.scene; c = s.cycles; vl = s.view_layers[0]; o = dict(x.split("=") for x in opt)
c.samples = int(n); c.use_adaptive_sampling = True; c.adaptive_threshold = float(o.get("seuil", .02)); c.use_denoising = o.get("debruite", "1") == "1"; c.denoiser = 'OPENIMAGEDENOISE'; c.denoising_prefilter = 'ACCURATE'; c.max_bounces = 6; c.diffuse_bounces = 2; c.glossy_bounces = 4; c.transmission_bounces = 4; c.transparent_max_bounces = 16; c.volume_bounces = 0; c.sample_clamp_indirect = 4; c.caustics_reflective = False; c.caustics_refractive = False; c.use_light_tree = True; c.blur_glossy = .5; c.seed = int(o.get("graine", 0))
if o.get("groupes", "0") == "0":
    for g in list(vl.lightgroups): vl.lightgroups.remove(g) if hasattr(vl.lightgroups, "remove") else None
s.render.resolution_x = int(L); s.render.resolution_y = int(L) * 9 // 16; vl.use_pass_z = True; vl.use_pass_mist = False
if brume == "0": bpy.data.objects["brume"].hide_render = True
elif brume != "1": next(q for q in bpy.data.materials["M_brume"].node_tree.nodes if "Volume" in q.bl_idname).inputs["Density"].default_value = float(brume)
if "zone" in o: a = [float(x) for x in o["zone"].split(",")]; s.render.use_border = True; s.render.use_crop_to_border = True; s.render.border_min_x, s.render.border_max_x, s.render.border_min_y, s.render.border_max_y = a[0], a[1], 1 - a[3], 1 - a[2]
f = s.render.image_settings; f.media_type = 'MULTI_LAYER_IMAGE' if hasattr(f, "media_type") else f.media_type; f.file_format = 'OPEN_EXR_MULTILAYER'; f.color_depth = '16'; f.exr_codec = 'ZIP'
t = time.time(); s.render.filepath = out; bpy.ops.render.render(write_still=True); print("RENDU", round(time.time() - t, 1), "s", flush=True)
