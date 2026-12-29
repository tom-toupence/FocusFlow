# Developpement photo : pluie, halo, halation, vignettage, AgX (Blender), grain.  python post.py entree.exr sortie.jpg [cle=valeur ...]
import sys, math, os, time, tempfile
import numpy as np, OpenEXR
from PIL import Image
from scipy.ndimage import gaussian_filter, zoom
def developpe(C, Zb, o=None):
    """C : image lineaire, Zb : profondeur, o : reglages ; renvoie l'image finie en 8 bits"""
    import bpy
    o = o or {}; F = lambda k, d: float(o.get(k, d)); H, W, _ = C.shape; k = W / 1920; C = np.minimum(np.nan_to_num(C.astype(np.float32), posinf=50), 60); r = np.random.default_rng(int(F("graine", 4)))
    fpx = F("f", 24) / 36 * W; lum = lambda a: a @ np.array([.2126, .7152, .0722], np.float32)
    def flou(a, s):
        """flou gaussien large, calcule a basse resolution"""
        q = max(1, int(s / 5)); 
        if q == 1: return np.dstack([gaussian_filter(a[..., i], s, mode='nearest') for i in range(a.shape[2])]) if a.ndim == 3 else gaussian_filter(a, s, mode='nearest')
        h, w = a.shape[:2]; hp, wp = math.ceil(h / q) * q, math.ceil(w / q) * q; b = np.pad(a, ((0, hp - h), (0, wp - w)) + ((0, 0),) * (a.ndim - 2), mode='edge'); b = b.reshape(hp // q, q, wp // q, q, *a.shape[2:]).mean((1, 3)); b = np.dstack([gaussian_filter(b[..., i], s / q, mode='nearest') for i in range(a.shape[2])]) if a.ndim == 3 else gaussian_filter(b, s / q, mode='nearest'); y = (np.arange(h) + .5) / q - .5; x = (np.arange(w) + .5) / q - .5; y0 = np.clip(np.floor(y).astype(int), 0, b.shape[0] - 2); x0 = np.clip(np.floor(x).astype(int), 0, b.shape[1] - 2); fy = np.clip(y - y0, 0, 1)[:, None]; fx = np.clip(x - x0, 0, 1)[None, :]
        if a.ndim == 3: fy, fx = fy[..., None], fx[..., None]
        g = lambda i, j: b[np.ix_(y0 + i, x0 + j)]; return (g(0, 0) * (1 - fy) + g(1, 0) * fy) * (1 - fx) + (g(0, 1) * (1 - fy) + g(1, 1) * fy) * fx
    def pose_(cv, x, y, v):
        x0 = np.floor(x).astype(int); y0 = np.floor(y).astype(int); fx, fy = x - x0, y - y0
        for i, j, w in ((0, 0, (1 - fx) * (1 - fy)), (1, 0, fx * (1 - fy)), (0, 1, (1 - fx) * fy), (1, 1, fx * fy)): m = (x0 + i >= 0) & (x0 + i < W) & (y0 + j >= 0) & (y0 + j < H); np.add.at(cv, ((y0 + j)[m], (x0 + i)[m]), (w * v)[m])
    if F("brume", .35) > 0:      # brume legere : la lumiere des enseignes se diffuse avec la distance
        Z = np.minimum(Zb, 2600); b1 = F("brume", .35) / 2100; tr = np.exp(-np.maximum(Z - 70, 0) * b1)[..., None]; M = np.minimum(C, 9); d = np.clip((Z - 120) / 900, 0, 1)[..., None] * F("diffus", .2); C = C * (1 - d) + (flou(C, 1.6 * k) * .6 + flou(M, 6 * k) * .4) * d
        lueur = flou(M, 45 * k) * .45 + flou(M, 150 * k) * .55; C = C * tr + (lueur * .95 + np.array([.030, .024, .024], np.float32) * F("voile", .12)) * (1 - tr)
    if F("pluie", 1.6) > 0:      # gouttes en 3D, masquees par la profondeur, floutees par leur distance
        env = flou(np.minimum(C, 8), 90 * k) * .75 + flou(np.minimum(C, 14), 22 * k) * .25; n = int(90000); D = 34 * r.random(n) ** (1 / 3); ok = D > 1.1; D = D[ok]; n = len(D); X = (r.random(n) * 1.1 - .05) * W; Y = (r.random(n) * 1.1 - .05) * H; Lg = .15 * fpx / D * r.uniform(.7, 1.2, n); a = np.radians(r.normal(5, 1.6, n)); d = r.gamma(3, .45, n) * .001 + .0007; xi, yi = np.clip(X, 0, W - 1).astype(int), np.clip(Y, 0, H - 1).astype(int); v = Zb[yi, xi] > D; e = d * fpx / D * (d / .15) * F("pluie", 1.6) * 6.5; pas = np.maximum(2, np.ceil(Lg).astype(int)); foc = 16.0; coc = np.abs(1 / D - 1 / foc) * (.035 ** 2 / F("ouv", 1.8)) / .036 * W
        for lo, hi in ((0, .7), (.7, 2), (2, 5), (5, 12), (12, 99)):
            m = v & (coc * .5 >= lo) & (coc * .5 < hi)
            if not m.any(): continue
            cv = np.zeros((H, W), np.float32); idx = np.repeat(np.flatnonzero(m), pas[m]); u = np.concatenate([(np.arange(q) + .5) / q - .5 for q in pas[m]]); prof = 1 - (2 * np.abs(u)) ** 3; pose_(cv, X[idx] + np.sin(a[idx]) * Lg[idx] * u, Y[idx] + np.cos(a[idx]) * Lg[idx] * u, e[idx] * prof); s_ = max(.45 * k, np.median(coc[m]) * .42); cv = gaussian_filter(cv, s_); C = C + cv[..., None] * env * 1.15
    B = F("halo", .07); g = sum(w * flou(C, s * k) for s, w in ((2.2, .40), (8, .25), (28, .17), (90, .11), (260, .07))); C = C * (1 - B) + g * B
    h = np.maximum(C - 1.4, 0); h = np.minimum(h, 8); C = C + (flou(h, 9 * k) * .6 + flou(h, 24 * k) * .4) * np.array([.075, .020, .004], np.float32) * F("halation", 1)
    hdr = F("hdr", .76)
    if hdr < 1:                 # ombres remontees et hautes lumieres retenues, comme au developpement d'un fichier brut (filtre guide sur le log de la luminance)
        from scipy.ndimage import uniform_filter
        x_ = np.log2(np.maximum(lum(C), 1e-5) + .0025); u_ = max(3, int(56 * k)); m_ = lambda a: uniform_filter(a, u_, mode='nearest'); mu = m_(x_); va = np.maximum(m_(x_ * x_) - mu * mu, 0); a_ = va / (va + .55); base = m_(a_) * x_ + m_(mu * (1 - a_)); piv = math.log2(F("pivot", .32)); g_ = (base - piv) * (np.where(base < piv, hdr, F("hautes", .80)) - 1); C = C * np.exp2(np.clip(g_, -3, F("ombres", 2.2)))[..., None]
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); rr = np.hypot(xx - W / 2, yy - H / 2) / math.hypot(W / 2, H / 2); C = C * (1 - F("vign", .22) * rr[..., None] ** 2.6)
    if F("ca", 1) > 0:      # legere aberration chromatique laterale
        from scipy.ndimage import map_coordinates
        for i, z in ((0, 1 + .00045 * F("ca", 1)), (2, 1 - .00045 * F("ca", 1))): C[..., i] = map_coordinates(C[..., i], [(yy - H / 2) / z + H / 2, (xx - W / 2) / z + W / 2], order=1, mode='nearest')
    s = bpy.context.scene; s.view_settings.view_transform = 'AgX'; s.view_settings.look = o.get("look", "AgX - Medium High Contrast"); s.view_settings.exposure = F("expo", .35); s.render.image_settings.file_format = 'TIFF'; s.render.image_settings.color_mode = 'RGB'; s.render.image_settings.color_depth = '16'
    im = bpy.data.images.new("t", W, H, float_buffer=True); im.colorspace_settings.name = 'Linear Rec.709'; im.pixels.foreach_set(np.dstack([C, np.ones((H, W), np.float32)])[::-1].astype(np.float32).ravel()); tmp = f"{tempfile.gettempdir()}/post{os.getpid()}.tif"; im.save_render(tmp, scene=s); j = bpy.data.images.load(tmp); j.colorspace_settings.name = 'Non-Color'; b = np.empty(W * H * 4, np.float32); j.pixels.foreach_get(b); P = b.reshape(H, W, 4)[::-1, :, :3].copy(); os.remove(tmp); bpy.data.images.remove(im); bpy.data.images.remove(j)
    # etalonnage : noirs, contraste local a deux echelles, nettete, couleurs
    n0 = F("noir", .060); P = np.clip((P - n0) / (1 - n0), 0, 1); l = lum(P); mi = 4 * l * (1 - l) * .8 + .2; P = P + ((l - flou(l, 36 * k)) * F("clarte", .30) * mi + (l - flou(l, 7 * k)) * F("detail", .30) * mi + np.clip(l - gaussian_filter(l, max(.7, 1.05 * k)), -.09, .09) * F("net", .55))[..., None]
    l = lum(P)[..., None]; viv = P.max(2, keepdims=True) - P.min(2, keepdims=True); P = l + (P - l) * (F("sat", 1.12) + F("vib", .45) * (1 - np.clip(viv * 1.6, 0, 1))); l = lum(P)[..., None]
    v_ = F("vire", 1); om = (np.clip(1 - l / .55, 0, 1) ** 1.5) * np.clip(l / .10, 0, 1); P = P + om * np.array([-.020, .008, .010], np.float32) * v_      # teinte des ombres : bleu vert, comme les tubes fluorescents de la gare
    l = lum(P)[..., None]; G = F("grain", .5); q = r.normal(size=(H, W, 3)).astype(np.float32); q = np.dstack([gaussian_filter(q[..., i], .62) for i in range(3)]) * 1.9; q = q * .45 + q.mean(2, keepdims=True) * 1.1; P = P + q * G * (.0135 + .012 * (1 - np.abs(l * 2 - .8).clip(0, 1)))
    return (np.clip(P, 0, 1) * 255 + .5).astype(np.uint8)
if __name__ == "__main__":
    src, out, *opt = sys.argv[1:]; o = dict(x.split("=") for x in opt); t0 = time.time(); f = OpenEXR.File(src); ch = {k: v.pixels for p in f.parts for k, v in p.channels.items()}
    P = developpe(ch["ViewLayer.Combined"][..., :3], ch["ViewLayer.Depth.Z"].astype(np.float32), o); Image.fromarray(P).save(out, quality=int(float(o.get("q", 94))), subsampling=0); print("post", P.shape[1], P.shape[0], round(time.time() - t0, 1), "s", "lum mediane", round(float(np.median(P @ [.2126, .7152, .0722])) / 255, 3))
