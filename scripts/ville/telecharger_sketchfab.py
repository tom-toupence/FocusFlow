# Telecharge des modeles Sketchfab (CC-BY ou CC0 seulement) : python telecharger_sketchfab.py <format> <uid>...
# La cle d'API n'est jamais dans le code : elle est ajoutee par le proxy de l'environnement (secret reseau api.sketchfab.com)
import json, os, subprocess, sys, zipfile, concurrent.futures as cf
fmt, *ps = sys.argv[1:]; os.makedirs('meta', exist_ok=True)
def curl(u, out=None):
    return subprocess.run(["curl","-sSL","--retry","3","--max-time","280","-A","asset-fetch/1.0",u]+(["-o",out] if out else []),capture_output=True).stdout
def f(u):
    p = u[:8]; root = f"sk/{p}_{fmt}"
    if os.path.isdir(root) and os.listdir(root): return p, "deja la"
    info = json.loads(curl("https://api.sketchfab.com/v3/models/"+u)); json.dump(info, open(f"meta/{p}.json","w"))
    lic = (info.get("license") or {}).get("label")
    if lic not in ("CC Attribution", "CC0 Public Domain"): return p, "REFUSE licence "+str(lic)
    j = json.loads(curl(f"https://api.sketchfab.com/v3/models/{u}/download")); a = j.get(fmt)
    if not a: return p, "format absent, dispo : "+",".join(j)
    os.makedirs(root); z = f"{root}/archive.zip" if fmt in ("gltf","source") else f"{root}/model.{fmt}"; curl(a["url"], z); n = os.path.getsize(z)
    if n != a["size"]: return p, f"taille {n} au lieu de {a['size']}"
    names = []
    if z.endswith(".zip") and zipfile.is_zipfile(z):
        with zipfile.ZipFile(z) as zf:
            base = os.path.realpath(root)
            for m in zf.infolist():
                t = os.path.realpath(os.path.join(root, m.filename))
                if not t.startswith(base + os.sep) or (m.external_attr >> 16) & 0o170000 == 0o120000: return p, "archive suspecte "+m.filename
            zf.extractall(root); names = zf.namelist()
        os.remove(z)
    return p, f"{n/1e6:.0f} Mo | {info['name'][:40]} | {info['user']['displayName']} | {[x for x in names if not x.endswith('/') and 'textures/' not in x][:6]}"
with cf.ThreadPoolExecutor(6) as ex:
    for r in ex.map(f, ps): print(*r, sep=" | ", flush=True)
