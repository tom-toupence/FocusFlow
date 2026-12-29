# Montage de la sequence : debruitage des calques, minutage des lumieres, images intermediaires, developpement photo
#   python sequence.py debruite <cles>                              cXXX.exr -> cXXX.npy (calques propres)
#   python sequence.py images <cles> <sortie> n=600 [part=0/4]      images de la sequence
#   python sequence.py images <cles> <sortie> t=0,.2,.5             quelques instants choisis
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ctypes, glob, importlib.util, math, time
import numpy as np, cv2
from PIL import Image
from plan import trajet
CAL = "fenetres magasin ens_angle ens_droite ens_avenue ens_gauche ens_loin ecr_angle ecr_autres rue_carrefour rue_gare rue_loin vehicules train balises ciel".split(); LOIN = 20000.
class Debruiteur:
    """Open Image Denoise fourni avec Blender, appele calque par calque"""
    def __init__(s):
        L = s.L = ctypes.CDLL(importlib.util.find_spec("bpy").submodule_search_locations[0] + "/lib/libOpenImageDenoise.so.2"); P, C, I, Z, B = ctypes.c_void_p, ctypes.c_char_p, ctypes.c_int, ctypes.c_size_t, ctypes.c_bool
        for n, r, a in (("NewDevice", P, [I]), ("CommitDevice", None, [P]), ("NewFilter", P, [P, C]), ("SetSharedFilterImage", None, [P, C, P, I, Z, Z, Z, Z, Z]), ("SetFilterBool", None, [P, C, B]), ("CommitFilter", None, [P]), ("ExecuteFilter", None, [P]), ("ReleaseFilter", None, [P]), ("GetDeviceError", I, [P, ctypes.POINTER(C)])): f = getattr(L, "oidn" + n); f.restype, f.argtypes = r, a
        s.d = L.oidnNewDevice(0); L.oidnCommitDevice(s.d); s.err()
    def err(s):
        m = ctypes.c_char_p()
        if s.L.oidnGetDeviceError(s.d, ctypes.byref(m)): raise RuntimeError(m.value.decode())
    def __call__(s, hdr=True, **im):
        a = {k: np.ascontiguousarray(v, np.float32) for k, v in im.items()}; h, w, _ = next(iter(a.values())).shape; a["output"] = np.empty((h, w, 3), np.float32); f = s.L.oidnNewFilter(s.d, b"RT")
        for k, v in a.items(): s.L.oidnSetSharedFilterImage(f, k.encode(), v.ctypes.data, 3, w, h, 0, 0, 0)
        if "color" in a: s.L.oidnSetFilterBool(f, b"hdr", hdr); s.L.oidnSetFilterBool(f, b"cleanAux", True)
        s.L.oidnCommitFilter(f); s.L.oidnExecuteFilter(f); s.err(); s.L.oidnReleaseFilter(f); return a["output"]
def debruite(dossier):
    import OpenEXR
    D = Debruiteur()
    for p in sorted(glob.glob(dossier + "/c???.exr")):
        q = p[:-4] + ".npy"
        if os.path.exists(q): continue
        t = time.time(); ch = {k.replace("ViewLayer.", ""): v.pixels for P in OpenEXR.File(p).parts for k, v in P.channels.items()}; g = lambda n: np.nan_to_num(np.asarray(ch[n] if n in ch else np.dstack([ch[f"{n}.{x}"] for x in "XYZ"]) if n + ".X" in ch else np.zeros((*ch["Depth.Z"].shape, 3)), np.float32)[..., :3], posinf=60); al, no = D(albedo=g("Denoising Albedo")), D(normal=g("Denoising Normal"))
        R = [np.maximum(D(color=np.minimum(g("Combined_" + c), 60), albedo=al, normal=no), 0) for c in CAL] + [g("ordre")]; Z = np.minimum(np.asarray(ch["Depth.Z"], np.float32), LOIN); np.save(q + ".tmp.npy", np.concatenate(R + [Z[..., None], np.asarray(ch["Mist.Z" if "Mist.Z" in ch else "Mist"], np.float32).reshape(*Z.shape, 1)], 2).astype(np.float16)); os.replace(q + ".tmp.npy", q); print("PROPRE", os.path.basename(q), round(time.time() - t, 1), flush=True)
# ------------------------------------------------ minutage : t = avancement du defilement, de 0 a 1
def liss(x, a, b): x = np.clip((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x)
def ligne(t, *P):
    """courbe par points, douce aux points"""
    for (a, u), (b, v) in zip(P, P[1:]):
        if t <= b: return u + (v - u) * float(liss(t, a, b))
    return P[-1][1]
DEBUT = dict(magasin=.66, ens_loin=.55, ens_gauche=.63, ens_avenue=.69, ens_droite=.75, ens_angle=.79, ecr_autres=.73, ecr_angle=.86, rue_loin=.53, rue_gare=.58, rue_carrefour=.64, vehicules=.57, train=.55, balises=.22)
def camera(t, a=.25):
    """avancement de la camera : depart et arrivee en douceur, vitesse constante entre les deux"""
    x = min(max(t, 0), 1); x, s = (x, 1) if x <= .5 else (1 - x, -1); p = x * x / (2 * a * (1 - a)) if x < a else (x - a / 2) / (1 - a); return p if s > 0 else 1 - p
def fenetres(t): return ligne(t, (0, .045), (.14, .055), (.30, .16), (.45, .34), (.58, .42), (.80, .82), (.93, 1.))
def ciel(t): return ligne(t, (0, .22), (.14, .26), (.36, .62), (.54, .62), (.80, 1.), (1, 1.))
def nappe(t): return ligne(t, (0, .34), (.13, .38), (.36, 1.), (.53, 1.), (.78, .12), (.90, 0.), (1, 0.))
def allume(x):
    """neon qui s'amorce : trois battements puis plein feu ; x = temps depuis l'amorcage (1 = stable)"""
    return np.where(x <= 0, 0, np.where(x < .12, .75, np.where(x < .30, .04, np.where(x < .42, .9, np.where(x < .62, .10, np.where(x < 1, .55 + .45 * np.clip((x - .62) / .38, 0, 1), 1))))))
def rayon(H, W, f=24.):
    """longueur du rayon de chaque pixel, pour une profondeur de 1"""
    x, y = np.meshgrid((np.arange(W, dtype=np.float32) + .5 - W / 2) * 36 / f / W, (np.arange(H, dtype=np.float32) + .5 - H / 2) * 36 / f / W); return np.sqrt(1 + x * x + y * y)
class Prise:
    """une vraie prise de vue : calques, profondeur, et tour d'allumage de chaque vitre et de chaque enseigne"""
    def __init__(s, p):
        K = np.load(p).astype(np.float32); n = 3 * len(CAL); s.L, o, s.Z, M = K[..., :n], np.clip(K[..., n:n + 3], 0, 1), K[..., n + 3], K[..., n + 4]; c = np.ones((3, 3), np.uint8); s.Z1, s.Z2 = cv2.erode(s.Z, c), cv2.dilate(s.Z, c); m1, m2 = [np.sqrt(np.clip(z * rayon(*s.Z.shape) / 3000, 0, 1)) for z in (s.Z1, s.Z2)]; s.fond = np.where(m2 - m1 > .01, np.clip((M - m1) / np.maximum(m2 - m1, .01), 0, 1), 0); f, e = o[..., 1], o[..., 2]; q = np.maximum(f + e, 1e-3); r = np.clip(o[..., 0] / q, 0, 1); s.rang, s.part = [], []
        for c in (f, e):          # pixel net : meme tour qu'au moins deux voisins ; ailleurs (bord entre deux vitres), "doux" prend la moyenne des voisins nets
            net = (c > .95 * q) & (q > .05); v = sum(np.roll(net, d, (0, 1)) & (np.abs(np.roll(r, d, (0, 1)) - r) < .006) for d in ((-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1))); net = (net & (v >= 2)).astype(np.float32); w = (c / q) ** 6 * c; w = w.astype(np.float32); s.rang.append((np.where((net > 0) | (c is f), r, cv2.blur(r * w, (5, 5)) / np.maximum(cv2.blur(w, (5, 5)), 1e-6)), net)); s.part.append(c / (c + .02 * (1 - c)))          # presque toute la lumiere d'un bord vient de la vitre
        s.air = np.exp(-(np.clip(3000 * M * M / rayon(*s.Z.shape), 70, 2600) - 70) / 6000)          # part de lumiere qui traverse l'air, lissee sur les bords : une antenne fine reste fine
        s.ecrans = []          # surface des ecrans geants : leur image reste un peu visible quand ils sont eteints, il faut la masquer
        for c, n in (("ecr_angle", 61), ("ecr_autres", 25)):
            n = int(n * o.shape[1] / 960) | 1; m = cv2.morphologyEx((s.L[..., 3 * CAL.index(c):][..., :3].max(2) > .45).astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)); m = cv2.morphologyEx(cv2.copyMakeBorder(m, n, n, n, n, cv2.BORDER_CONSTANT), cv2.MORPH_CLOSE, np.ones((n, n), np.uint8))[n:-n, n:-n]; s.ecrans.append((c, cv2.GaussianBlur(m.astype(np.float32), (0, 0), .7)))
def doux(g, net):
    """allumage de chaque pixel, bords lisses"""
    g = g.astype(np.float32); a, b = cv2.blur(g * net, (3, 3)), cv2.blur(net, (3, 3)); return np.where((net > 0) | (b < .05), g, a / np.maximum(b, .05))
def compose(K, t):
    """image lineaire a l'instant t, a partir des calques d'une prise de vue"""
    C = np.zeros((*K.Z.shape, 3), np.float32); T = fenetres(t); ((rf, nf), (re, _)), (f, e) = K.rang, K.part
    for i, c in enumerate(CAL):
        if c == "ciel": G = ciel(t)
        elif c == "fenetres": G = (1 - f) * T + f * doux(np.clip((T * 1.03 - rf) / .03, 0, 1), nf)
        elif c.startswith("ens"): x = (t - DEBUT[c]) / .11; G = (1 - e) * float(liss(x, 0, 1)) + e * allume((x - re * .62) / .38)          # un neon fin prend le tour moyen de son panneau
        elif c.startswith("ecr"): G = float(liss(t, DEBUT[c], DEBUT[c] + .05)) ** 1.6          # ecrans geants : montee franche, sans clignotement (surface trop grande)
        else: G = float(liss(t, DEBUT[c], DEBUT[c] + .06))
        if np.max(G) <= 0: continue
        L = K.L[..., 3 * i:3 * i + 3]
        if c == "ciel": l = L.mean(2, keepdims=True); L = l + (L - l) * ligne(t, (0, .3), (.52, .3), (.82, 1))          # dans le noir, les objets eteints perdent leur couleur
        C += L * (G[..., None] if np.ndim(G) else np.float32(G))
    for c, m in K.ecrans: C *= 1 - .93 * (1 - float(liss(t, DEBUT[c], DEBUT[c] + .05))) * m[..., None]          # un ecran eteint est noir
    return C
# ------------------------------------------------ images intermediaires : chaque pixel est replace d'apres sa profondeur
class Cam:
    def __init__(s, u, W, H):
        k = trajet(u); a, b = math.radians(90 - k["inc"]), math.radians(k["lacet"]); s.p = np.array(k["pos"], np.float32); s.R = np.array([[math.cos(b), -math.sin(b), 0], [math.sin(b), math.cos(b), 0], [0, 0, 1]]) @ np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]]); s.R = s.R.astype(np.float32); s.f = k["f"] / 36 * W; s.W, s.H = W, H; x, y = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32)); s.d = np.stack([(x + .5 - W / 2) / s.f, (H / 2 - y - .5) / s.f, -np.ones_like(x)], -1); s.k = k
    def monde(s, Z): return (s.d * Z[..., None]) @ s.R.T + s.p
    def ecran(s, P): q = (P - s.p) @ s.R; z = np.maximum(-q[..., 2], .05); return q[..., 0] / z * s.f + s.W / 2 - .5, s.H / 2 - .5 - q[..., 1] / z * s.f, z
def reporte(Z, A, T):
    """profondeur de la prise A vue depuis la camera T"""
    x, y, z = T.ecran(A.monde(Z)); xi, yi = np.rint(x).astype(int).ravel(), np.rint(y).astype(int).ravel(); z = z.ravel(); m = (xi >= 0) & (xi < T.W) & (yi >= 0) & (yi < T.H); xi, yi, z = xi[m], yi[m], z[m]; k = np.argsort(-z, kind="stable"); D = np.full((T.H, T.W), np.inf, np.float32); D[yi[k], xi[k]] = z[k]; return D
def poids(u, n):
    """poids des trois prises les plus proches : melange regulier, pour une nettete constante tout au long du trajet"""
    c = min(max(int(round(u)), 0), n - 1); d = u - c; return {i: p for i, p in ((c - 1, .5 * (.5 - d) ** 2), (c, .75 - d * d), (c + 1, .5 * (.5 + d) ** 2)) if 0 <= i < n and p > 1e-3}
def entre(X, u, n, T):
    """image vue par T a la position u du trajet ; X(i) = image, profondeur et camera de la prise i"""
    G = {i: (*X(i), p) for i, p in poids(u, n).items()}; D = np.full((T.H, T.W), np.inf, np.float32)
    for i in {int(u), min(int(u) + 1, n - 1)} & set(G): D = np.minimum(D, reporte(G[i][1], G[i][2], T))
    for _ in range(4):          # petits trous : voisin le plus eloigne
        t = ~np.isfinite(D)
        if not t.any(): break
        q = cv2.dilate(np.where(t, 0, D).astype(np.float32), np.ones((3, 3), np.uint8)); D = np.where(t & (q > 0), q, D)
    D = np.where(np.isfinite(D), D, LOIN); P = T.monde(D); S, w = 0, 0
    for C, Z, c, p in G.values():
        x, y, z = c.ecran(P); x, y = x.astype(np.float32), y.astype(np.float32); I = cv2.remap(np.log1p(8 * C), x, y, cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REPLICATE); Zs = cv2.remap(Z, x, y, cv2.INTER_NEAREST, borderMode=cv2.BORDER_REPLICATE); ok = (np.abs(Zs - z) < .012 * z + .35) & (x > -.6) & (x < c.W - .4) & (y > -.6) & (y < c.H - .4); q = (p * np.where(ok, 1, .002) + 1e-6).astype(np.float32)[..., None]; S = S + np.maximum(I, 0) * q; w = w + q
    I = S / w; B = cv2.GaussianBlur(I, (0, 0), 1.); I = B + (I - B) / (.97 + .08 * (1 - 2 * abs(u - round(u))) ** 2); return np.maximum(np.expm1(I) / 8, 0), D
def voile(C, K, T, g):
    """nappe de brume eclairee par la ville : les immeubles s'y decoupent, plan par plan"""
    if g <= 0: return C
    i = math.radians(T.k["inc"]); X, Y = T.d[..., 0], T.d[..., 1]; s = -math.sin(i) + Y * math.cos(i); n = np.sqrt(1 + X * X + Y * Y); h0 = 110.
    def passe(Z):
        """lumiere qui traverse la brume jusqu'a la profondeur Z ; la nappe est plus dense pres du sol"""
        Z = np.minimum(Z, 6000); a = s * Z / h0; q = np.where(np.abs(a) < 1e-3, Z, (1 - np.exp(-np.clip(a, -30, 60))) * h0 / np.where(np.abs(s) < 1e-6, 1e-6, s)); return np.exp(-np.minimum(n * q * math.exp(-T.k["pos"][2] / h0) * g / 620, 20))
    tr = ((1 - K.fond) * passe(np.where(K.fond > 0, K.Z1, K.Z)) + K.fond * passe(K.Z2))[..., None]; az = np.degrees(np.arctan(X)) - T.k["lacet"]; el = np.degrees(np.arctan2(s, np.sqrt(np.maximum(n * n - s * s, 1e-6))))
    L = np.exp(-np.maximum(el, 0) / 7.5)[..., None] * (np.array([.080, .104, .124], np.float32) + np.exp(-((az + 14) / 22) ** 2)[..., None] * np.array([.150, .104, .062], np.float32)) + np.array([.0026, .0036, .0048], np.float32); return C * tr + L * g ** .3 * (1 - tr)
def images(dossier, sortie, **o):
    from post import developpe
    F = sorted(glob.glob(dossier + "/c???.npy")); os.makedirs(sortie, exist_ok=True); n = int(o.get("n", 600)); i0, k0 = [int(x) for x in o.get("part", "0/1").split("/")]; TT = [(f"t{float(x):.3f}", float(x), 7) for x in o["t"].split(",")] if "t" in o else [(f"{i:04d}", i / (n - 1), i) for i in range(i0, n, k0)]; cle = {}
    NB = int(o.get("cles", len(F)))
    def prise(i):
        for k in [k for k in cle if abs(k - i) > 2]: del cle[k]
        if i not in cle: cle[i] = Prise(f"{dossier}/c{i:03d}.npy")
        return cle[i]
    for nom, t, gr in TT:
        p = f"{sortie}/{nom}.jpg"
        if os.path.exists(p): continue
        t0 = time.time(); u = camera(t) * (NB - 1); H, W = prise(round(u)).Z.shape
        def vue(i): k, c = prise(i), Cam(i / (NB - 1), W, H); return np.dstack([voile(compose(k, t), k, c, nappe(t)), k.air]).astype(np.float32), k.Z1, c
        C, Z = entre(vue, u, NB, Cam(u / (NB - 1), W, H)); Z = np.where(Z < 70, Z, 70 - 6000 * np.log(np.clip(C[..., 3], .655, 1))); C = C[..., :3]
        P = developpe(C, Z, dict(graine=gr + 11, pluie=ligne(t, (0, .9), (.3, 1.6), (1, 1.6)), hdr=ligne(t, (0, .92), (.35, .84), (.60, .80), (.9, .76), (1, .76)), vib=ligne(t, (0, .30), (.52, .30), (.80, .45)), net=ligne(t, (0, .15), (.5, .30), (.85, .55), (1, .55)), detail=ligne(t, (0, .10), (.5, .18), (.85, .30), (1, .30)), **{k: x for k, x in o.items() if k in ("expo", "brume", "voile")})); Image.fromarray(P).save(p + ".tmp.jpg", quality=95, subsampling=0); os.replace(p + ".tmp.jpg", p); print("OK", nom, round(time.time() - t0, 1), flush=True)
if __name__ == "__main__":
    o = dict(a.split("=", 1) for a in sys.argv[2:] if "=" in a); globals()[sys.argv[1]](*[a for a in sys.argv[2:] if "=" not in a], **o)
