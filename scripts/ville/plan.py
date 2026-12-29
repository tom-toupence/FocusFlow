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
