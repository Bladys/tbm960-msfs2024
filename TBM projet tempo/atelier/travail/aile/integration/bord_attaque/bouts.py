"""bouts des boudins 2G et 3G lus sur N694PB, TBM 980 AOPA, EBACE 554 et F-HEGM, avec les caméras calées"""
import sys, json, math, numpy as np; sys.dont_write_bytecode = True
from cale import G, least_squares
np.set_printoptions(suppress=True, precision=2, linewidth=190)
C = json.load(open("cams.json")); DEC = {"hegm": (0, .02, -.47), "eb554": (0, .21, -.45), "n694": (0, .21, -.45), "a980": (0, .21, -.45), "hegmc": (0, 0, 0)}
def pj(k, X): c = C[k]; d = (np.atleast_2d(X) - (np.array(c["pos"]) + DEC[k])) @ np.array(c["R"]).T; return np.stack([c["cx"] + c["f"] * d[:, 0] / d[:, 2], c["cy"] + c["f"] * d[:, 1] / d[:, 2]], 1)
def sur(k, px, x0, h=.02, mir=False):
    """point de la peau (x, v) vu au pixel px, face visible"""
    B = None; o = np.array(C[k]["pos"]) + DEC[k]
    for v in (-7, -5, -4, -3, -2, -1, 0, 1, 2, 3):
        r = least_squares(lambda w: pj(k, G.PEAU.point(np.array([[-w[0], w[1]]]), h))[0] - px, [x0, v], x_scale=[1, .5]); n = G.PEAU.normale(np.array([[-r.x[0], r.x[1]]]))[0]; X = G.PEAU.point(np.array([[-r.x[0], r.x[1]]]))[0]
        if r.cost < 1 and float((o - X) @ n) > 0 and (B is None or np.linalg.norm(X - o) < B[0] - 1e-3): B = (np.linalg.norm(X - o), r.x, X)
    return None if B is None else (B[1], B[2])
def dit(k, nom, L, x0):
    r = [sur(k, p, x0) for p in L]; print("%-6s %-34s" % (k, nom), " ".join("--" if z is None else "(x %.2f v %.2f a %.2f)" % (z[0][0], z[0][1], z[1][2]) for z in r))
z8 = lambda ox, oy, L: [(ox + x / 8, oy + y / 8) for x, y in L]
print("miroir a980 ?", np.linalg.det(np.array(C["a980"]["R"])), C["a980"]["pos"])
if __name__ == "__main__":
    dit("n694", "3G bout", z8(2900, 1920, [(870, 570), (820, 630), (780, 690), (750, 760), (725, 870), (722, 930), (740, 990), (790, 1030)]), 184.5)
    dit("n694", "oreille bord libre (peau)", z8(2900, 1920, [(790, 505), (700, 650), (640, 850), (610, 960)]), 184)
    dit("a980", "3G bout", z8(3260, 650, [(285, 690), (340, 730), (400, 780), (450, 840), (480, 880), (515, 935)]), 184.5)
    dit("a980", "2G bout", z8(3260, 650, [(862, 285), (910, 310), (960, 340), (1010, 385)]), 170)
    dit("a980", "vis 2G", z8(3260, 650, [(945, 255), (1085, 160), (1220, 70)]), 165); dit("a980", "vis 3G", z8(3260, 650, [(230, 750), (95, 845)]), 188)
    for k in ("hegm", "hegmc"):
        dit(k, "3G bout", [(3340 + u / 2.5, 1280 + v / 2.5) for u, v in [(848, 215), (700, 420), (560, 640), (470, 840), (400, 1040), (380, 1190), (395, 1300), (440, 1390), (540, 1490), (610, 1540), (685, 1583)]], 184.5)
