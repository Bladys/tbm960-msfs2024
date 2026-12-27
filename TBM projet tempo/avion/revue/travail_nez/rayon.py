import sys, math, types, numpy as np
from unittest.mock import MagicMock
for _m in ("bpy", "bmesh", "mathutils", "mathutils.bvhtree", "mathutils.geometry"): sys.modules[_m] = MagicMock()
sys.dont_write_bytecode = True
sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/src")
import pieces_capot as P
print("A_S", P.A_S)
def cam(centre, d, large, ratio, W=1600, foc=70):
    B = lambda p: np.array([p[0], -p[2], p[1]], float); c = B(centre); z = B(d); z /= np.linalg.norm(z); x = np.cross([0, 0, 1], z); x /= np.linalg.norm(x); y = np.cross(z, x); H = int(W * ratio); o = c + z * large * foc / 36
    def r(px, py):
        v = x * ((px + .5) / W - .5) + y * ((.5 * H - py - .5) / W) - z * foc / 36; return o, v / np.linalg.norm(v)
    return r
C = {}
def larg(s, y):
    k = round(s * 5) / 5
    if k not in C: C[k] = P.demi(k)
    d = C[k]; i = np.argsort(d[:, 1]); return float(np.interp(y, d[i, 1], d[i, 0]))
def touche(r, px, py, c):
    o, v = r(px, py); t = np.linspace(60, 190, 5200)
    for u in t:
        p = o + v * u; x, y, a = p[0] * c, p[2], -p[1]; s = P.A_S - a
        if 6.5 < s < 73 and -23 < y < 5 and 0 < x < larg(s, y): return s, a, x, y
    return None
r = cam((12, -4, -34), (.80, .10, .55), 74, .62); print("k14 gauche")
for q in ((500, 688), (600, 703), (700, 718), (800, 722), (900, 729), (920, 729), (1100, 714), (1300, 698), (1500, 681), (1580, 675)): print(q, ["%.2f" % v for v in touche(r, *q, 1) or ()])
r = cam((-12, -4, -34), (-.80, .10, .55), 74, .62); print("k15 droite")
for q in ((20, 673), (200, 689), (400, 707), (600, 724), (700, 727), (900, 720), (1050, 703), (1200, 686)): print(q, ["%.2f" % v for v in touche(r, *q, -1) or ()])
