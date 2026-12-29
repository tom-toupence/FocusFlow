# Convertit les woff2 (OFL) en ttf : sous-ensemble japonais + latin
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from chemins import *
import glob, os, sys
from fontTools.ttLib import TTFont
src = RACINE + "assets/polices"; dst = src + "/ttf"; os.makedirs(dst, exist_ok=True)
poids = {"noto-sans-jp": ["400", "700", "900"], "noto-serif-jp": ["700", "900"], "shippori-mincho": ["800"], "kaisei-decol": ["700"]}
for d in sorted(glob.glob(src + "/*/package")):
    f = d.split("/")[-2]
    for w in poids.get(f, ["400"]):
        for sub in ("japanese", "latin"):
            p = f"{d}/files/{f}-{sub}-{w}-normal.woff2"
            if os.path.exists(f"{dst}/{f}-{w}-{sub}.ttf") and os.path.getsize(f"{dst}/{f}-{w}-{sub}.ttf") > 999: continue
            if os.path.exists(p): t = TTFont(p); t.flavor = None; t.save(f"{dst}/{f}-{w}-{sub}.ttf")
            else: print("absent", p)
print(len(os.listdir(dst)), "ttf")
