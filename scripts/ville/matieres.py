# Matieres de la ville : textures scannees Poly Haven en projection boite, vitres "Nuit", enseignes, diodes
from nuit import *; import glob, os, sys
PH = RACINE + "assets/ph/"; TX = RACINE + "tokyo/tex/"
def _img(p, nc=False):
    im = bpy.data.images.load(p, check_existing=True)
    if nc: im.colorspace_settings.name = 'Non-Color'
    return im
charge_img = _img
def ph(d, x): return next(f for f in sorted(glob.glob(f"{PH}{d}/textures/{d}_{x}_*")) if not f.endswith(".exr") or x != "diff")
def neuf(nom):
    m = bpy.data.materials.new(nom); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); return m, t, G(t)
def fin(m, t, g, b): o = g.n('OutputMaterial'); t.links.new(b.outputs[0], o.inputs[0]); return m
def mur(nom, tex, teinte, ech=3., rug=.6, coul=.5, coat=.25, met=0, sat=1.):
    """mur : texture scannee teintee, coulures de pluie, salissures"""
    if nom in bpy.data.materials: return bpy.data.materials[nom]
    m, t, g = neuf(nom); tc = g.n('TexCoord'); mp = g.n('Mapping'); t.links.new(tc.outputs['Object'], mp.inputs[0]); mp.inputs['Scale'].default_value = (1 / ech,) * 3; c = g.n('TexImage', image=_img(ph(tex, "diff")), projection='BOX', projection_blend=.15); t.links.new(mp.outputs[0], c.inputs[0]); hs = g.n('HueSaturation'); hs.inputs['Saturation'].default_value = sat; t.links.new(c.outputs[0], hs.inputs['Color'])
    ms = g.n('Mapping'); t.links.new(tc.outputs['Object'], ms.inputs[0]); ms.inputs['Scale'].default_value = (1.1, 1.1, .07); n1 = g.n('TexNoise'); n1.inputs['Scale'].default_value = 1.; n1.inputs['Detail'].default_value = 6; t.links.new(ms.outputs[0], n1.inputs['Vector']); n2 = g.n('TexNoise'); n2.inputs['Scale'].default_value = .13; n2.inputs['Detail'].default_value = 4; t.links.new(tc.outputs['Object'], n2.inputs['Vector'])
    s = g.liss(X(g, n1.outputs[0]), .35, .65, 1 - .55 * coul, 1.08) * g.liss(X(g, n2.outputs[0]), .3, .7, .72, 1.1); col = g.mix(1., hs.outputs[0], (*teinte, 1), 'MULTIPLY'); col = g.mix(1., col, g.gris(s), 'MULTIPLY'); b = g.n('BsdfPrincipled'); t.links.new(col, b.inputs['Base Color']); g.lie(b.inputs['Roughness'], rug); b.inputs['Coat Weight'].default_value = coat; b.inputs['Coat Roughness'].default_value = .18; b.inputs['Metallic'].default_value = met
    return fin(m, t, g, b)
def uni(nom, col, rug=.5, met=0, coat=0):
    if nom in bpy.data.materials: return bpy.data.materials[nom]
    m, t, g = neuf(nom); b = g.n('BsdfPrincipled'); b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rug; b.inputs['Metallic'].default_value = met; b.inputs['Coat Weight'].default_value = coat; b.inputs['Coat Roughness'].default_value = .1; return fin(m, t, g, b)
def vue(g, k=.42):
    """1 pour la lumiere envoyee dans la scene, k pour ce que voit directement la camera"""
    return 1 - X(g, g.n('LightPath').outputs['Is Camera Ray']) * (1 - k)
def enseigne(nom, atlas, f=7., albedo=.30):
    """face de caisson lumineux ; l'attribut force module chaque enseigne"""
    if nom in bpy.data.materials: return bpy.data.materials[nom]
    m, t, g = neuf(nom); i = g.n('TexImage', image=_img(TX + atlas), extension='EXTEND'); a = g.n('Attribute', attribute_name="force"); b = g.n('BsdfPrincipled'); b.inputs['Roughness'].default_value = .2; t.links.new(g.mix(1., i.outputs[0], (albedo,) * 3 + (1,), 'MULTIPLY'), b.inputs['Base Color']); t.links.new(i.outputs[0], b.inputs['Emission Color']); g.lie(b.inputs['Emission Strength'], X(g, a.outputs['Fac']) * f * vue(g)); hs = g.n('HueSaturation'); hs.inputs['Saturation'].default_value = 1.18; t.links.new(i.outputs[0], hs.inputs['Color']); t.links.new(hs.outputs[0], b.inputs['Emission Color']); return fin(m, t, g, b)
def diode(nom="B_led", f=10., echant='NONE'):
    if nom in bpy.data.materials: return bpy.data.materials[nom]
    m, t, g = neuf(nom); a = g.n('Attribute', attribute_name="force"); c = g.n('Attribute', attribute_name="teinte"); e = g.n('Emission'); t.links.new(c.outputs['Color'], e.inputs[0]); g.lie(e.inputs[1], X(g, a.outputs['Fac']) * f * vue(g, .30)); m.cycles.emission_sampling = echant; return fin(m, t, g, e)
MURS = {"carreau_blanc": ("concrete_tiles_02", (1.45, 1.42, 1.36), 3.2, .45), "carreau_beige": ("concrete_tiles_02", (1.25, 1.08, .86), 3.0, .45), "carreau_brun": ("brown_brick_02", (.75, .62, .55), 2.4, .4), "beton": ("concrete_wall_008", (.85, .86, .88), 3.4, .7), "beton_clair": ("concrete_wall_008", (1.35, 1.34, 1.3), 3.4, .6), "brique": ("factory_brick", (.8, .7, .66), 2.6, .5), "tole_grise": ("box_profile_metal_sheet", (.7, .74, .8), 2.4, .4), "tole_blanche": ("metal_plate_02", (1.6, 1.6, 1.58), 3.0, .35), "sombre": ("metal_plate_02", (.22, .23, .25), 3.0, .3), "noir": ("dark_brick_wall", (.42, .42, .45), 2.4, .4), "bleu_gris": ("concrete_tiles_02", (.62, .72, .86), 3.0, .4)}
def mat_mur(k): t, c, e, r = MURS[k]; return mur("M_" + k, t, c, e, r, sat=.8 if k != "brique" else 1)
