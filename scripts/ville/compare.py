# Compare une image a la photo de reference : python compare.py image.jpg sortie.jpg photo.jpg
import sys, numpy as np, colorsys
from PIL import Image
R = Image.open(sys.argv[3]).convert("RGB"); A = Image.open(sys.argv[1]).convert("RGB")
def st(im, nom):
    a = np.asarray(im, np.float32) / 255; l = a @ [.2126, .7152, .0722]; mx, mn = a.max(2), a.min(2); s = np.where(mx > .02, (mx - mn) / np.maximum(mx, 1e-3), 0); h = a.shape[0]
    print(f"{nom:9s} lum moy {l.mean():.3f} med {np.median(l):.3f} p5 {np.percentile(l,5):.3f} p25 {np.percentile(l,25):.3f} p75 {np.percentile(l,75):.3f} p95 {np.percentile(l,95):.3f} p99 {np.percentile(l,99):.3f} | sat moy {s.mean():.3f} sat (lum>.3) {s[l>.3].mean():.3f} vives {((s>.55)&(mx>.45)).mean():.3f} | ciel {(a[:int(h*.10)].reshape(-1,3).mean(0)*255).round(0)}")
    g = l; gx = np.abs(np.diff(g, axis=1)).mean(); print("          contraste local", round(float(gx), 4))
st(R, "photo"); st(A, "rendu"); st(A.resize((int(A.width * 616 / A.height * .86), int(616 * .86))), "rendu red")
h = 900; r = R.resize((int(R.width * h / R.height), h), Image.LANCZOS); a = A.resize((int(A.width * h / A.height), h), Image.LANCZOS); w = r.width; x = int(a.width * .47); c = a.crop((x, 0, x + w, h)); o = Image.new("RGB", (w * 2 + 10, h)); o.paste(r, (0, 0)); o.paste(c, (w + 10, 0)); o.save(sys.argv[2], quality=90)
