# Verifie la licence et les mentions de chaque modele reellement charge.  python -I licences.py dossier_meta prefixe...
import json, glob, sys
D = sys.argv[1]
for p in sys.argv[2:]:
    f = sorted(glob.glob(f"{D}/{p}*.json"))
    if not f: print(p, "METADONNEES ABSENTES"); continue
    d = json.load(open(f[0])); l = d.get("license") or {}; t = [x.get("name", x) if isinstance(x, dict) else x for x in d.get("tags", [])]; x = " ".join(map(str, t)) + " " + (d.get("description") or ""); no = any(k in x.lower().replace(" ", "").replace("-", "") for k in ("noai", "notai", "noartificial"))
    print(f"{p}\t{l.get('label') if isinstance(l, dict) else l}\t{'NOAI' if no else 'ok'}\t{d['name']}\t{d['user']['displayName']}\t{d.get('viewerUrl')}")
