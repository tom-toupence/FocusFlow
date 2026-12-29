# Plan de la ville : repere de l'avenue (t vers la droite, s vers le fond), camera, projection
import math
A0, ANG = (52., 60.), math.radians(23.06)
CAM = dict(pos=(0, 0, 52.), f=24., inc=14.)
def monde(t, s): c, i = math.cos(ANG), math.sin(ANG); return A0[0] + t * c - s * i, A0[1] + t * i + s * c
def local(x, y): c, i = math.cos(ANG), math.sin(ANG); x -= A0[0]; y -= A0[1]; return x * c + y * i, -x * i + y * c
def proj(t, s, z=0, cam=CAM):
    x, y = monde(t, s); x -= cam["pos"][0]; y -= cam["pos"][1]; f = cam["f"] / 36 * 1920; a = math.radians(cam["inc"]); h = z - cam["pos"][2]; d = y * math.cos(a) - h * math.sin(a); return round(960 + f * x / d), round(540 - f * (y * math.sin(a) + h * math.cos(a)) / d), round(d)
def visible(t, s, h=30, marge=60, cam=CAM):
    P = [proj(t, s, z, cam) for z in (0, h)]; return P[0][2] > 5 and -marge < P[0][0] < 1920 + marge and P[1][1] < 1080 + marge * 2
# Trajet de la sequence : depart bas et proche (silhouettes sur le ciel), arrivee sur l'image validee.  x, y, z, inclinaison, lacet
TRAJET = [(-13, 40, 19.5, -3.2, -10), (-8.6, 28.5, 28.5, .6, -6.6), (-3.4, 13.5, 41, 7.4, -2.6), (0, 0, 52, 14, 0)]
def trajet(u):
    """camera a l'avancement u (0 a 1) : courbe lisse par les points de TRAJET"""
    n = len(TRAJET) - 1; i = min(int(u * n), n - 1); v = u * n - i; P = lambda k: TRAJET[k] if 0 <= k <= n else tuple(2 * a - b for a, b in zip(TRAJET[min(max(k, 0), n)], TRAJET[1 if k < 0 else n - 1]))
    x, y, z, inc, lacet = [b + .5 * v * (c - a + v * (2 * a - 5 * b + 4 * c - d + v * (3 * (b - c) + d - a))) for a, b, c, d in zip(P(i - 1), P(i), P(i + 1), P(i + 2))]
    return dict(pos=(x, y, z), f=24., inc=inc, lacet=lacet)
