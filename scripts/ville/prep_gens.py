# Passants (Renderpeople, CC-BY 4.0) poses avec un parapluie : python prep_gens.py sortie.blend prefixe:nom:pose ...   avant vers +X, metres, pieds au sol
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from chemins import *
import bpy, sys, math
from mathutils import Vector, Matrix
SK = RACINE + "assets/sk/"; out, *defs = sys.argv[1:]; garde = []
bpy.ops.wm.read_factory_settings(use_empty=True); C = bpy.context; s = C.scene
def parapluie(nom, main, tete, mat):
    """toile a 8 baleines, cordes entre baleines, mat et crosse"""
    import bmesh
    bm = bmesh.new(); n, k, NR, R, P = 8, 6, 9, .53, .25; dessus = tete + Vector((.03, 0, .24)); axe = (dessus - main).normalized(); g = []
    for i in range(NR + 1):
        r = i / NR; l = []
        for j in range(n * k):
            th = 2 * math.pi * j / (n * k); tl = (j % k) / k * 2 * math.pi / n - math.pi / n; c = math.cos(math.pi / n) / math.cos(tl); creux = 1 - .055 * r ** 3 * (1 - (abs(tl) / (math.pi / n)) ** 2); q = 1 + (c * creux - 1) * min(1, r * 1.3)
            l.append(bm.verts.new((R * r * q * math.cos(th), R * r * q * math.sin(th), -P * (r ** 2.0) * (1 + .12 * r ** 4) - .012 * r * (1 - (abs(tl) / (math.pi / n)) ** 2))) if i else None)
        g.append(l)
    c0 = bm.verts.new((0, 0, .004)); N = n * k
    for j in range(N): bm.faces.new((c0, g[1][j], g[1][(j + 1) % N]))
    for i in range(1, NR):
        for j in range(N): bm.faces.new((g[i][j], g[i + 1][j], g[i + 1][(j + 1) % N], g[i][(j + 1) % N]))
    for f in bm.faces: f.smooth = True; f.material_index = 0
    def tube(p, q, r, m, seg=8):
        p, q = Vector(p), Vector(q); d = (q - p); L = d.length; rot = d.to_track_quat('Z', 'Y').to_matrix().to_4x4(); a = [[bm.verts.new((Matrix.Translation(p) @ rot) @ Vector((r * math.cos(2 * math.pi * t / seg), r * math.sin(2 * math.pi * t / seg), z))) for t in range(seg)] for z in (0, L)]
        for t in range(seg): f = bm.faces.new((a[0][t], a[0][(t + 1) % seg], a[1][(t + 1) % seg], a[1][t])); f.smooth = True; f.material_index = m
    L = (dessus - main).length; tube((0, 0, -L - .12), (0, 0, .055), .0055, 1)
    for b in range(n):
        th = 2 * math.pi * b / n; pr = lambda r: Vector((R * r * math.cos(th), R * r * math.sin(th), -P * r ** 2 * (1 + .12 * r ** 4) - .006)); [tube(pr(a / 6), pr((a + 1) / 6), .0022, 1, 5) for a in range(6)]; tube((0, 0, -.27), pr(.5), .002, 1, 5)
    y = [Vector((0, 0, -L - .12))] + [Vector((.045 - .045 * math.cos(t), 0, -L - .2 - .045 * math.sin(t))) for t in [math.pi * u / 8 for u in range(9)]]
    for a, b in zip(y, y[1:]): tube(a, b, .010, 2, 8)
    me = bpy.data.meshes.new(nom); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(nom, me); s.collection.objects.link(o)
    for m in ("pp_toile", "pp_metal", "pp_crosse"): me.materials.append(bpy.data.materials.get(m) or bpy.data.materials.new(m))
    me.transform(Matrix.Translation(dessus) @ axe.to_track_quat('Z', 'Y').to_matrix().to_4x4()); return o
for d in defs:
    k, nom, pose = d.split(":"); avant = set(bpy.data.objects); m0 = set(bpy.data.materials); bpy.ops.import_scene.gltf(filepath=f"{SK}{k}_gltf/scene.gltf"); C.view_layer.update(); new = [o for o in bpy.data.objects if o not in avant]
    arm = next(o for o in new if o.type == 'ARMATURE'); arm.animation_data_clear(); [setattr(b, "matrix_basis", Matrix()) for b in arm.pose.bones]; C.view_layer.update(); peaux = [o for o in new if o.type == 'MESH' and "Icosphere" not in o.name]; W = arm.matrix_world; Wi = W.inverted(); B = {b.name: b for b in arm.pose.bones}
    MX = {"ball": "ToeBase", "foot": "Foot", "upperleg": "UpLeg", "lowerleg": "Leg", "upperarm": "Arm", "lowerarm": "ForeArm", "hand": "Hand", "shoulder": "Shoulder"}; mix = any("mixamorig" in n for n in B)
    def os_(p):
        if mix:
            c = {"l": "Left", "r": "Right"}.get(p[-1]) if p[-2:] in ("_l", "_r") else None
            if c: r = p[:-2].split("_"); q = c + (MX[r[0]] if r[0] in MX else f"Hand{r[0].capitalize()}{int(r[1])}")
            else: q = {"spine_01": "Spine", "spine_03": "Spine2", "neck": "Neck", "head": "Head", "hip": "Hips", "head_end": "HeadTop_End"}[p]
            p = "mixamorig:" + q
        return next(b for n, b in B.items() if n.startswith(p) and n[len(p):].strip("_").isdigit())
    tete = lambda b: W @ b.head
    av = tete(os_("ball_l")) - tete(os_("foot_l")); av.z = 0; F = av.normalized(); U = Vector((0, 0, 1)); G = U.cross(F)          # avant, haut, gauche
    def vise(a, b, f, u, g):
        C.view_layer.update(); p, c = os_(a), os_(b); cur = (tete(c) - tete(p)).normalized(); but = (F * f + U * u + G * g).normalized(); q = cur.rotation_difference(but).to_matrix().to_4x4(); h = tete(p); p.matrix = Wi @ (Matrix.Translation(h) @ q @ Matrix.Translation(-h)) @ W @ p.matrix; C.view_layer.update()
    m = pose.startswith("marche"); sg = -1 if pose.endswith("2") else 1; a, b = ("l", "r") if sg > 0 else ("r", "l"); ga = 1 if a == "l" else -1
    vise("spine_01", "spine_03", .05 if m else .01, 1, 0)
    if m:
        vise(f"upperleg_{a}", f"lowerleg_{a}", .42, -1, .03 * ga); vise(f"lowerleg_{a}", f"foot_{a}", .14, -1, .0); vise(f"foot_{a}", f"ball_{a}", 1, -.18, .06 * ga)
        vise(f"upperleg_{b}", f"lowerleg_{b}", -.20, -1, -.02 * ga); vise(f"lowerleg_{b}", f"foot_{b}", -.62, -1, .0); vise(f"foot_{b}", f"ball_{b}", 1, -1.05, -.06 * ga)
    else:
        vise("upperleg_l", "lowerleg_l", .06, -1, .05); vise("lowerleg_l", "foot_l", -.04, -1, .02); vise("upperleg_r", "lowerleg_r", .0, -1, -.05); vise("lowerleg_r", "foot_r", -.03, -1, -.02); vise("foot_l", "ball_l", 1, -.42, .22); vise("foot_r", "ball_r", 1, -.42, -.12)
    vise("shoulder_r", "upperarm_r", -.02, -.05, -1); vise("upperarm_r", "lowerarm_r", .32, -1, -.10); vise("lowerarm_r", "hand_r", .62, .80, .30); vise("hand_r", "middle_01_r", .75, .35, .35)
    vise("shoulder_l", "upperarm_l", -.02, -.05, 1); vise("upperarm_l", "lowerarm_l", -.22 if m else -.05, -1, .13); vise("lowerarm_l", "hand_l", .22 if m else .10, -1, .04); vise("hand_l", "middle_01_l", .10, -1, .0)
    for dg in ("index", "middle", "ring", "pinky"): vise(f"{dg}_01_r", f"{dg}_02_r", .35, -.1, 1); vise(f"{dg}_02_r", f"{dg}_03_r", -.8, -.1, .5); vise(f"{dg}_01_l", f"{dg}_02_l", .15, -1, -.25); vise(f"{dg}_02_l", f"{dg}_03_l", .1, -.8, -.7)
    if pose.endswith("tete"): vise("neck", "head", .22, 1, 0)
    dgr = C.evaluated_depsgraph_get(); L_ = []
    for mesh in peaux: me = bpy.data.meshes.new_from_object(mesh.evaluated_get(dgr), preserve_all_data_layers=True, depsgraph=dgr); me.transform(mesh.matrix_world); o = bpy.data.objects.new(nom, me); s.collection.objects.link(o); L_.append(o)
    if len(L_) > 1:
        with C.temp_override(active_object=L_[0], selected_editable_objects=L_, selected_objects=L_): bpy.ops.object.join()
    o = L_[0]; me = o.data; o.name = me.name = nom
    main = (tete(os_("hand_r")) + tete(os_("middle_01_r"))) / 2; tt = tete(os_("head")) if mix else tete(os_("head_end")); piv = tete(os_("hip"))
    zs = [v.co.z for v in me.vertices]; R = Matrix(((F.x, F.y, 0, 0), (G.x, G.y, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1))); T = Matrix.Scale(1 if mix else .01, 4) @ R @ Matrix.Translation(-Vector((piv.x, piv.y, min(zs)))); me.transform(T); main, tt = T @ main, T @ tt
    if pose != "sans": pp = parapluie(nom + "_pp", main, Vector((tt.x * .5 + main.x * .5, tt.y * .45 + main.y * .55, max(v.co.z for v in me.vertices))), None); garde.append(pp)
    for mt in set(bpy.data.materials) - m0:
        if not mt.name.startswith("pp_"): mt.name = f"{nom}.{mt.name}"
    for q in new: bpy.data.objects.remove(q)
    garde.append(o); C.view_layer.update(); print(nom, pose, "|", [round(x, 2) for x in o.dimensions], "| faces", len(me.polygons), "| main", [round(x, 2) for x in main], "tete", [round(x, 2) for x in tt], [x.name for x in me.materials], flush=True)
bpy.ops.file.pack_all(); bpy.data.libraries.write(out, set(garde), fake_user=True, compress=False)
