# Atlas de 32 interieurs (panoramas CC0 Poly Haven), dont 16 avec rideaux ou stores
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from chemins import *
import numpy as np
from PIL import Image, ImageFilter
V = RACINE + "ville/"; z = np.load(V + "vues_int.npz"); D = dict(zip(z["noms"].tolist(), z["v"].astype(np.float32))); r = np.random.default_rng(5); n = 256
ch = ["comfy_cafe:3", "comfy_cafe:6", "decor_shop:2", "decor_shop:4", "warm_restaurant_night:2", "warm_restaurant_night:5", "warm_bar:3", "hotel_room:3", "wooden_lounge:3", "cinema_lobby:5", "surgery:3", "anniversary_lounge:3", "colorful_studio:3", "christmas_photo_studio_04:4", "phone_shop:4", "billiard_hall:5",
      "comfy_cafe:2", "decor_shop:5", "warm_restaurant_night:3", "warm_bar:4", "hotel_room:6", "wooden_lounge:6", "cinema_lobby:2", "surgery:1", "anniversary_lounge:4", "colorful_studio:4", "christmas_photo_studio_04:6", "en_suite:1", "fireplace:4", "gym_entrance:2", "decor_shop:3", "christmas_photo_studio_04:7"]
A = np.zeros((4 * n, 8 * n, 3), np.float32); yy, xx = np.mgrid[0:n, 0:n] / n
for i, c in enumerate(ch):
    v = D[c]; v = np.minimum(v, 3.0); g = v.mean(2, keepdims=True); v = g + (v - g) * .85
    if i >= 16:
        k = i % 4; plis = .55 + .45 * np.sin(xx * r.uniform(50, 90) + 1.5 * np.sin(xx * 23 + i)); tis = np.array([[.62, .50, .36], [.55, .56, .55], [.60, .42, .30], [.42, .48, .55]][k], np.float32) * .42
        if k == 3: m = ((yy * 26) % 1 < .62).astype(np.float32) * (yy < r.uniform(.45, 1)); v = v * (1 - .85 * m[..., None]) + tis * m[..., None] * .9          # store a lamelles
        else: a, b = r.uniform(.12, .42), r.uniform(.12, .42); m = np.clip((a - xx) / .02, 0, 1) + np.clip((xx - 1 + b) / .02, 0, 1); m = np.clip(m, 0, 1); v = v * (1 - m[..., None]) + tis * (plis * m)[..., None]
    A[(i // 8) * n:(i // 8 + 1) * n, (i % 8) * n:(i % 8 + 1) * n] = v
s = lambda x: np.where(x <= .0031308, x * 12.92, 1.055 * np.maximum(x, 1e-6) ** (1 / 2.4) - .055); Image.fromarray((np.clip(s(A / 1.6), 0, 1) * 255).astype(np.uint8)).save(V + "ens/interieurs.png"); print("ok")
