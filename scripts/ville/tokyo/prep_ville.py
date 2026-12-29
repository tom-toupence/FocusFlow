# Bibliotheque d'immeubles en metres, poses au sol, fenetres de nuit : python prep_ville.py sortie.blend groupe
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from chemins import *
import bpy, bmesh, math, glob, numpy as np
from mathutils import Matrix, Vector
from nuit import *
from masques import D
SK = RACINE + "assets/sk/"; TX = RACINE + "tokyo/tex/"
def joint(k, nom, ech, rz=0, filtre=None, eclate=False):
    """importe un glTF, joint ses maillages, met a l'echelle, centre et pose au sol"""
    avant = set(bpy.data.objects); m0 = set(bpy.data.materials); bpy.ops.import_scene.gltf(filepath=f"{SK}{k}_gltf/scene.gltf"); bpy.context.view_layer.update(); new = [o for o in bpy.data.objects if o not in avant]; ms = [o for o in new if o.type == 'MESH' and "Icosphere" not in o.name and (filtre is None or filtre(o))]
    for o in ms:
        me = o.data.copy() if o.data.users > 1 else o.data; o.data = me; mw = o.matrix_world.copy(); o.parent = None; o.matrix_world = Matrix(); me.transform(mw)
        if mw.determinant() < 0: me.flip_normals()
        for md in list(o.modifiers): o.modifiers.remove(md)
        me.name = o.name
    for m in set(bpy.data.materials) - m0: m.name = f"{nom}.{m.name}"
    if not eclate and len(ms) > 1:
        with bpy.context.temp_override(active_object=ms[0], selected_editable_objects=ms, selected_objects=ms): bpy.ops.object.join()
        ms = ms[:1]
    for q in new:
        try:
            if q not in ms: bpy.data.objects.remove(q)
        except ReferenceError: pass
    for i, o in enumerate(ms):
        me = o.data; me.transform(Matrix.Rotation(math.radians(rz), 4, 'Z')); a = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", a); a = a.reshape(-1, 3); lo, hi = a.min(0), a.max(0)
        me.transform(Matrix.Scale(ech, 4) @ Matrix.Translation(-Vector(((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, lo[2])))); o.name = me.name = nom if not eclate else f"{nom}{i:02d}"; o.location = (0, 0, 0)
    bpy.context.view_layer.update(); return ms
def etage(me, k):
    """hauteur d'etage et decalage mesures sur la facade du modele"""
    w = D[k]; x0, y0, x1, y1 = w[3]; per, y = w[4], w[5]; uv = me.uv_layers.active.data; H, Z = [], []
    for p in me.polygons:
        if abs(p.normal.z) > .1: continue
        U = [uv[i].uv for i in p.loop_indices]; V = [me.vertices[i].co.z for i in p.vertices]; cu, cv = (sum(u.x for u in U) / len(U)) % 1 * 100, (1 - sum(u.y for u in U) / len(U)) % 1 * 100
        if not (x0 < cu < x1 and y0 < cv < y1): continue
        i, j = max(range(len(V)), key=V.__getitem__), min(range(len(V)), key=V.__getitem__); dv = (U[i].y - U[j].y) * 100; dz = V[i] - V[j]
        if dz < 2 or abs(dv) < 1: continue
        a = dz / dv; H.append(abs(a) * per); Z.append((V[i] - (U[i].y * 100 - (100 - y)) * a, dz * p.area))
    h = float(np.median(H)); return h, float(np.median([z[0] % h for z in Z]))
def mat_texture(nom, k, h, z, L=3.4, p=.5, chaud=.3, f=1.):
    m = bpy.data.materials.new(nom); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); g = G(t); c = g.n('TexImage', image=bpy.data.images.load(f"{TX}{k}_c.png", check_existing=True)); q = g.n('TexImage', image=bpy.data.images.load(f"{TX}{k}_m.png", check_existing=True)); q.image.colorspace_settings.name = 'Non-Color'; s = g.n('SeparateColor'); t.links.new(q.outputs[0], s.inputs[0]); mv, me = X(g, s.outputs[0]), X(g, s.outputs[1])
    # salissures a grande echelle pour casser la repetition
    tc = g.n('TexCoord'); no = g.n('TexNoise'); no.inputs['Scale'].default_value = .12; no.inputs['Detail'].default_value = 5; t.links.new(tc.outputs['Object'], no.inputs['Vector']); sal = g.liss(X(g, no.outputs[0]), .3, .7, .55, 1.1)
    n = noeud(g, Etage=h, Base=z, Largeur=L, Profondeur=6., Allume=p, Chaud=chaud, Force=f); b = g.n('BsdfPrincipled'); g.lie(b.inputs['Base Color'], g.mix(1., c.outputs[0], g.gris(sal), 'MULTIPLY')); g.lie(b.inputs['Roughness'], .75 - .68 * mv); g.lie(b.inputs['Specular IOR Level'], .5)
    e = g.mix(1., n.outputs[0], g.gris(mv), 'MULTIPLY'); v = g.mix(1., c.outputs[0], g.gris(me * 5), 'MULTIPLY'); e = g.mix(1., e, v, 'ADD'); g.lie(b.inputs['Emission Color'], e); b.inputs['Emission Strength'].default_value = 1; o = g.n('OutputMaterial'); t.links.new(b.outputs[0], o.inputs[0]); m.cycles.emission_sampling = 'NONE'; return m
if __name__ == "__main__":
    out = sys.argv[1]; bpy.ops.wm.read_factory_settings(use_empty=True); garde = []
    for k, nom, kw in (("1f341f82", "b_ruban", dict(L=3.2, p=.6, chaud=.15)), ("dcf171dc", "b_pierre", dict(L=4.2, p=.45, chaud=.5)), ("4d2c3f34", "b_hotel", dict(L=3.6, p=.42, chaud=.85)), ("2dd3bdd5", "b_noir", dict(L=3.3, p=.6, chaud=.2)), ("be7583ca", "b_blocs", dict(L=3.4, p=.55, chaud=.3)), ("6488ad5e", "b_triangle", dict(L=3., p=.55, chaud=.2)), ("38dbab09", "b_courbe", dict(L=3.2, p=.62, chaud=.12)), ("3461ee8c", "b_bandes", dict(L=3.2, p=.58, chaud=.2)),
                       ("9e891744", "r_briques", dict(L=3.6, p=.45, chaud=.8)), ("2aaa4c5f", "r_carre", dict(L=3.6, p=.45, chaud=.8)), ("168f378f", "r_balcons", dict(L=3.6, p=.5, chaud=.75)), ("28941f01", "r_haut1", dict(L=3.2, p=.42, chaud=.75)), ("99f42491", "r_haut2", dict(L=3.2, p=.42, chaud=.7)), ("f2779648", "b_tour", dict(L=3.2, p=.55, chaud=.15)), ("14e3d574", "r_haut3", dict(L=3.2, p=.42, chaud=.8)), ("f8c0a550", "r_haut4", dict(L=3.4, p=.45, chaud=.7)), ("b3e16399", "r_haut5", dict(L=3.2, p=.42, chaud=.75)), ("9359c415", "r_haut6", dict(L=3.2, p=.42, chaud=.8))):
        o = joint(k, nom, .01)[0]; h, z = etage(o.data, k); h, z = (h / 2, z % (h / 2)) if h > 6 else (h, z); m = mat_texture("N_" + nom, k, h, z, **kw); o.data.materials.clear(); o.data.materials.append(m); [setattr(p, "material_index", 0) for p in o.data.polygons]; garde.append(o); print(nom, k, [round(x, 1) for x in o.dimensions], "etage", round(h, 2), "base", round(z, 2), flush=True)
    bpy.data.libraries.write(out, set(garde), fake_user=True)
