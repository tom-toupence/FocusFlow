# Vues droites tirees de panoramas d'interieurs CC0 (Poly Haven) : planche de choix, puis atlas de fenetres
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from chemins import *
import bpy, numpy as np, sys, glob, os, math
from PIL import Image, ImageDraw
H = RACINE + "assets/hdri/"; ids = sys.argv[2].split(","); n = 256; F = 1 / math.tan(math.radians(74 / 2)); out = []
for i in ids:
    im = bpy.data.images.load(f"{H}{i}_2k.exr"); w, h = im.size; a = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(a); a = a.reshape(h, w, 4)[::-1, :, :3]; yy, xx = np.mgrid[0:n, 0:n]; u, v = (xx + .5) / n * 2 - 1, 1 - (yy + .5) / n * 2
    for k in range(8):
        az = math.radians(k * 45); d = np.dstack([np.full_like(u, F), u, v - .05]); d /= np.linalg.norm(d, axis=2, keepdims=True); x = d[..., 0] * math.cos(az) - d[..., 1] * math.sin(az); y = d[..., 0] * math.sin(az) + d[..., 1] * math.cos(az); lon = np.arctan2(y, x); lat = np.arcsin(d[..., 2]); px = ((lon / (2 * np.pi) + .5) * w).astype(int) % w; py = np.clip(((.5 - lat / np.pi) * h).astype(int), 0, h - 1); c = a[py, px]; e = np.percentile(c.mean(2), 60); c = c * .30 / max(e, 1e-4); out.append((f"{i}:{k}", c)); 
    bpy.data.images.remove(im)
np.savez_compressed(RACINE + "ville/vues_int.npz", noms=np.array([o[0] for o in out]), v=np.array([o[1] for o in out], np.float16)) if sys.argv[1] == "tout" else None
s = Image.new("RGB", (8 * 150, len(ids) * 150)); d = ImageDraw.Draw(s)
for j, (nm, c) in enumerate(out): t = Image.fromarray((np.clip(1 - np.exp(-c * 1.6), 0, 1) ** (1 / 2.2) * 255).astype(np.uint8)).resize((148, 148)); s.paste(t, ((j % 8) * 150, (j // 8) * 150)); d.text(((j % 8) * 150 + 4, (j // 8) * 150 + 4), nm, fill=(255, 255, 0))
s.save(RACINE + "ville/planche_int.jpg", quality=85); print(len(out))
