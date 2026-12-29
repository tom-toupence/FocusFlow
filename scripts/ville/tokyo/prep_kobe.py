# Grand magasin (modele de Risatory) : marques et publicites retirees, vitrages allumes : python prep_kobe.py sortie.blend
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from prep_ville import *
from matieres import uni, neuf, fin, charge_img, TX as TX2
from PIL import Image, ImageDraw, ImageFont, ImageOps
bpy.ops.wm.read_factory_settings(use_empty=True); T = RACINE + "tokyo/tex/"; F9 = RACINE + "assets/polices/ttf/noto-serif-jp-900-japanese.ttf"; Fl = RACINE + "assets/polices/ttf/noto-serif-jp-700-latin.ttf"
def carte(nom, w, h, fond, txt, col, vert=False, sous=None):
    i = Image.new("RGB", (w, h), fond); d = ImageDraw.Draw(i)
    if vert: s = min(w * .8, h / (len(txt) + 1)); f = ImageFont.truetype(F9, int(s)); [d.text((w / 2, (k + 1) * h / (len(txt) + 1)), c, col, f, anchor="mm") for k, c in enumerate(txt)]
    else:
        s = min(h * (.5 if sous else .62), w * .9 / len(txt)); d.text((w / 2, h * (.4 if sous else .5)), txt, col, ImageFont.truetype(F9, int(s)), anchor="mm")
        if sous: d.text((w / 2, h * .78), sous, col, ImageFont.truetype(Fl, int(s * .32)), anchor="mm")
    i.save(T + nom); return T + nom
E_ = RACINE + "ville/ens/"
Q = {15: carte("gm_15.png", 1024, 512, (238, 240, 244), "夜空百貨店", (20, 50, 120), sous="YOZORA DEPARTMENT STORE"), 21: carte("gm_21.png", 1024, 1024, (36, 38, 58), "", (255, 255, 255)) if False else None, 18: carte("gm_18.png", 128, 2048, (250, 246, 236), "冬の灯り市開催中", (170, 30, 40), True), 19: carte("gm_19.png", 128, 2048, (24, 44, 110), "地下食品街夜九時迄", (255, 250, 235), True), 13: E_ + "affiche1.png", 9: E_ + "affiche2.png", 27: E_ + "affiche3.png"}
o = joint("106e7985", "gm", 1)[0]
def image_de(m): return next((n.image for n in m.node_tree.nodes if n.type == 'TEX_IMAGE' and n.image), None)
for m in o.data.materials:
    k = int(m.name.split("_")[-1].split(".")[0]); t = m.node_tree; b = next(n for n in t.nodes if n.type == 'BSDF_PRINCIPLED'); g = G(t); im = image_de(m)
    if k in Q and Q[k]:                       # panneaux redessines, orientation d'origine conservee
        n = next(n for n in t.nodes if n.type == 'TEX_IMAGE'); src = Image.open(Q[k]).convert("RGB"); p = f"{T}gm_{k}_f.png"; (ImageOps.flip(src) if k not in (99,) else src).save(p); n.image = charge_img(p); t.links.new(n.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = 5; b.inputs['Roughness'].default_value = .25
    elif k == 21:
        for l in list(b.inputs['Base Color'].links): t.links.remove(l)
        b.inputs['Base Color'].default_value = (.10, .09, .14, 1); b.inputs['Roughness'].default_value = .5
    elif k in (20, 26, 25, 23, 16, 14, 22, 12):   # vitrages photographies : allumes par travee
        n = next(n for n in t.nodes if n.type == 'TEX_IMAGE'); tc = g.n('TexCoord'); x, y, z = g.xyz(tc.outputs['Object']); a1, a2, a3, _ = g.alea(g.f(x / 3.2), g.f(y / 3.2), g.f(z / 4.1), k); on = (a1 < (.97 if k in (12, 14, 22) else .72)) * (.45 + .9 * a2); q = g.mix(1., g.mix(1., n.outputs[0], g.mix(a3, (1, .84, .62, 1), (.86, .95, 1, 1)), 'MULTIPLY'), g.gris(on), 'MULTIPLY'); t.links.new(q, b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = {12: 3.2, 14: 4., 22: 4., 16: 1.2}.get(k, 1.5); b.inputs['Roughness'].default_value = .12; m.cycles.emission_sampling = 'NONE'
    elif not b.inputs['Base Color'].links and k == 5: b.inputs['Base Color'].default_value = (.09, .07, .03, 1)
    b.inputs['Metallic'].default_value = 0
for i in bpy.data.images:
    if i.size[0] and max(i.size) > 1024: r = 1024 / max(i.size); i.scale(int(i.size[0] * r), int(i.size[1] * r)); i.pack()
o.name = "grandmag"; print([round(x, 1) for x in o.dimensions], len(o.data.polygons)); bpy.data.libraries.write(sys.argv[1], {o}, fake_user=True)
