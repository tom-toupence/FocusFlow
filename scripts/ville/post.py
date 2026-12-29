# Developpement photo : pluie, halo, halation, vignettage, AgX (Blender), grain.  python post.py entree.exr sortie.jpg [cle=valeur ...]
import sys, math, os, time
import numpy as np, OpenEXR
from PIL import Image
from scipy.ndimage import gaussian_filter, zoom
src, out, *opt = sys.argv[1:]; o = dict(x.split("=") for x in opt); F = lambda k, d: float(o.get(k, d)); t0 = time.time()
f = OpenEXR.File(src); ch = {k: v.pixels for p in f.parts for k, v in p.channels.items()}; C = ch["ViewLayer.Combined"][..., :3].astype(np.float32); Zb = ch["ViewLayer.Depth.Z"].astype(np.float32); H, W, _ = C.shape; k = W / 1920; C = np.nan_to_num(C, posinf=50); C = np.minimum(C, 60); r = np.random.default_rng(int(F("graine", 4)))
fpx = 35 / 36 * W; lum = lambda a: a @ np.array([.2126, .7152, .0722], np.float32)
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
if F("pluie", 1) > 0:      # gouttes en 3D, masquees par la profondeur, floutees par leur distance
    env = flou(np.minimum(C, 8), 90 * k) * .75 + flou(np.minimum(C, 14), 22 * k) * .25; n = int(70000); D = 26 * r.random(n) ** (1 / 3); ok = D > 1.1; D = D[ok]; n = len(D); X = (r.random(n) * 1.1 - .05) * W; Y = (r.random(n) * 1.1 - .05) * H; Lg = .15 * fpx / D * r.uniform(.7, 1.2, n); a = np.radians(r.normal(5, 1.6, n)); d = r.gamma(3, .45, n) * .001 + .0007; xi, yi = np.clip(X, 0, W - 1).astype(int), np.clip(Y, 0, H - 1).astype(int); v = Zb[yi, xi] > D; e = d * fpx / D * (d / .15) * F("pluie", 1) * 7.5; pas = np.maximum(2, np.ceil(Lg).astype(int)); foc = 16.0; coc = np.abs(1 / D - 1 / foc) * (.035 ** 2 / F("ouv", 1.8)) / .036 * W
    for lo, hi in ((0, .7), (.7, 2), (2, 5), (5, 12), (12, 99)):
        m = v & (coc * .5 >= lo) & (coc * .5 < hi)
        if not m.any(): continue
        cv = np.zeros((H, W), np.float32); idx = np.repeat(np.flatnonzero(m), pas[m]); u = np.concatenate([(np.arange(q) + .5) / q - .5 for q in pas[m]]); prof = 1 - (2 * np.abs(u)) ** 3; pose_(cv, X[idx] + np.sin(a[idx]) * Lg[idx] * u, Y[idx] + np.cos(a[idx]) * Lg[idx] * u, e[idx] * prof); s_ = max(.45 * k, np.median(coc[m]) * .42); cv = gaussian_filter(cv, s_); C = C + cv[..., None] * env * 1.15
    # eclaboussures sur la chaussee
    n = int(2600 * F("eclab", 1)); D = 3 + 22 * r.random(n) ** 1.3; X = r.random(n) * W; yh = H / 2 + math.tan(math.radians(5)) * fpx; Y = yh + 1.6 * fpx / D; ok = (Y < H - 2); X, Y, D = X[ok], Y[ok], D[ok]; zz = Zb[Y.astype(int), X.astype(int)]; ok = np.abs(zz - D) < D * .12; X, Y, D = X[ok], Y[ok], D[ok]; n = len(D); cv = np.zeros((H, W), np.float32)
    for q in range(7): an = r.uniform(-1.1, 1.1, n); ra = r.uniform(.004, .045, n) * fpx / D; pose_(cv, X + np.sin(an) * ra, Y - np.cos(an) * ra * .9, r.uniform(.3, 1, n) * np.minimum(1.2, (.006 * fpx / D)))
    cv = gaussian_filter(cv, .55 * k + .15); C = C + cv[..., None] * (flou(np.minimum(C, 5), 16 * k) * 1.1 + .01) * F("pluie", 1) * .8
B = F("halo", .13); g = sum(w * flou(C, s * k) for s, w in ((2.2, .40), (8, .25), (28, .17), (90, .11), (260, .07))); C = C * (1 - B) + g * B
h = np.maximum(C - 1.4, 0); h = np.minimum(h, 8); C = C + (flou(h, 9 * k) * .6 + flou(h, 24 * k) * .4) * np.array([.075, .020, .004], np.float32) * F("halation", 1)
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); rr = np.hypot(xx - W / 2, yy - H / 2) / math.hypot(W / 2, H / 2); C = C * (1 - F("vign", .30) * rr[..., None] ** 2.6)
if F("ca", 1) > 0:      # legere aberration chromatique laterale
    from scipy.ndimage import map_coordinates
    for i, z in ((0, 1 + .00045 * F("ca", 1)), (2, 1 - .00045 * F("ca", 1))): C[..., i] = map_coordinates(C[..., i], [(yy - H / 2) / z + H / 2, (xx - W / 2) / z + W / 2], order=1, mode='nearest')
import bpy
s = bpy.context.scene; s.view_settings.view_transform = 'AgX'; s.view_settings.look = o.get("look", "AgX - Medium High Contrast"); s.view_settings.exposure = F("expo", 0); s.render.image_settings.file_format = 'TIFF'; s.render.image_settings.color_mode = 'RGB'; s.render.image_settings.color_depth = '16'
im = bpy.data.images.new("t", W, H, float_buffer=True); im.colorspace_settings.name = 'Linear Rec.709'; im.pixels.foreach_set(np.dstack([C, np.ones((H, W), np.float32)])[::-1].astype(np.float32).ravel()); tmp = out + ".tif"; im.save_render(tmp, scene=s); j = bpy.data.images.load(tmp); j.colorspace_settings.name = 'Non-Color'; b = np.empty(W * H * 4, np.float32); j.pixels.foreach_get(b); P = b.reshape(H, W, 4)[::-1, :, :3].copy(); os.remove(tmp)
sat = F("sat", 1.12); l = lum(P)[..., None]; P = l + (P - l) * sat
G = F("grain", 1); q = r.normal(size=(H, W, 3)).astype(np.float32); q = np.dstack([gaussian_filter(q[..., i], .62) for i in range(3)]) * 1.9; q = q * .45 + q.mean(2, keepdims=True) * 1.1; P = P + q * G * (.0135 + .012 * (1 - np.abs(l * 2 - .8).clip(0, 1)))
Image.fromarray((np.clip(P, 0, 1) * 255 + .5).astype(np.uint8)).save(out, quality=int(F("q", 94)), subsampling=0); print("post", W, H, round(time.time() - t0, 1), "s", "lum mediane", round(float(np.median(l)), 3))
