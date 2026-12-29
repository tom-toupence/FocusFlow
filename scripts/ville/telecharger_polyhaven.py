# Telecharge des assets Poly Haven (CC0) : python telecharger_polyhaven.py <resolution> <id>...
import json, os, subprocess, sys, concurrent.futures as cf
UA = "asset-fetch/1.0"; res, *ids = sys.argv[1:]
def curl(u, out=None):
    a = ["curl", "-sSL", "--retry", "3", "--max-time", "240", "-A", UA, u] + (["-o", out] if out else [])
    return subprocess.run(a, capture_output=True).stdout
def files(i):
    d = json.loads(curl(f"https://api.polyhaven.com/files/{i}")); L = []
    if "blend" in d:
        r = res if res in d["blend"] else sorted(d["blend"], key=lambda x: int(x[:-1]))[-1]; b = d["blend"][r]["blend"]; root = f"ph/{i}"
        L.append((b["url"], f"{root}/{os.path.basename(b['url'])}", b["size"])); L += [(v["url"], f"{root}/{k}", v["size"]) for k, v in b.get("include", {}).items()]
    elif "hdri" in d:
        r = res if res in d["hdri"] else sorted(d["hdri"], key=lambda x: int(x[:-1]))[-1]; h = d["hdri"][r].get("exr") or d["hdri"][r]["hdr"]; L.append((h["url"], f"hdri/{os.path.basename(h['url'])}", h["size"]))
    return i, L
def dl(f):
    u, p, n = f; os.makedirs(os.path.dirname(p), exist_ok=True)
    if not (os.path.exists(p) and os.path.getsize(p) == n): curl(u, p)
    return os.path.exists(p) and os.path.getsize(p) == n, p, n
with cf.ThreadPoolExecutor(12) as ex:
    allf = [f for i, L in ex.map(files, ids) for f in L]; r = list(ex.map(dl, allf))
print(len(ids), "assets |", len(r), "fichiers |", round(sum(x[2] for x in r) / 1e6), "Mo | rates :", [x[1] for x in r if not x[0]])
