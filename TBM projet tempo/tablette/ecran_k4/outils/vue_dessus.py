# Silhouette de l'avion vue de dessus, relevee sur nos propres modeles 3D (avion/projet/model, version LOD2) : contours en metres.
# x : vers la droite ; y : vers l'arriere, depuis le repere des modules (axe de l'helice).  Usage : python vue_dessus.py [liste]
import json, pathlib, sys
import numpy as np
from PIL import Image, ImageDraw
ICI = pathlib.Path(__file__).resolve().parent; MOD = ICI.parents[2] / "avion" / "projet" / "model"
TYPES = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}; DIM = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}

def lire(nom, lod=2):
    J = json.load(open(MOD / ("TBM960_%s_LOD%d.gltf" % (nom, lod)), encoding="utf-8")); B = [(MOD / b["uri"]).read_bytes() for b in J["buffers"]]
    def acc(i):
        a = J["accessors"][i]; v = J["bufferViews"][a["bufferView"]]; t = np.dtype(TYPES[a["componentType"]]); d = DIM[a["type"]]; o = v.get("byteOffset", 0) + a.get("byteOffset", 0); pas = v.get("byteStride", t.itemsize * d)
        b = np.frombuffer(B[v["buffer"]], np.uint8, pas * (a["count"] - 1) + t.itemsize * d, o)
        return np.lib.stride_tricks.as_strided(b, (a["count"], t.itemsize * d), (pas, 1)).copy().view(t).reshape(a["count"], d)
    def mat(n):
        if "matrix" in n: return np.array(n["matrix"], float).reshape(4, 4).T
        x, y, z, w = n.get("rotation", [0, 0, 0, 1]); M = np.eye(4)
        M[:3, :3] = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]) * np.array(n.get("scale", [1, 1, 1])); M[:3, 3] = n.get("translation", [0, 0, 0]); return M
    res = []
    def va(i, M):
        n = J["nodes"][i]; M = M @ mat(n)
        if "mesh" in n and "skin" not in n:
            T = []
            for p in J["meshes"][n["mesh"]]["primitives"]:
                P = acc(p["attributes"]["POSITION"]).astype(float); I = acc(p["indices"]).ravel().astype(int) if "indices" in p else np.arange(len(P)); Q = (M @ np.c_[P, np.ones(len(P))].T).T[:, :3]; T.append(Q[I[: len(I) // 3 * 3]].reshape(-1, 3, 3))
            res.append((n.get("name", "?"), np.concatenate(T)))
        for c in n.get("children", []): va(c, M)
    for r in J["scenes"][J.get("scene", 0)]["nodes"]: va(r, np.eye(4))
    return res

if "liste" in sys.argv:
    for f in ("FUSELAGE", "CAPOT", "AILE_GAUCHE", "AILE_DROITE", "HELICE"):
        print("==", f)
        for n, T in lire(f): a, b = T.reshape(-1, 3).min(0), T.reshape(-1, 3).max(0); print("  %-34s %6d  x %7.3f %7.3f   y %7.3f %7.3f   z %7.3f %7.3f" % (n, len(T), a[0], b[0], a[1], b[1], a[2], b[2]))

E = 100      # 1 cm par point
def masque(tris):
    P = np.concatenate(tris)[:, :, [0, 2]] * [-1, -1]      # droite de l'avion a droite du dessin, nez en haut
    im = Image.new("L", (1400, 1200), 0); d = ImageDraw.Draw(im); Q = P * E + [700, 80]
    for t in Q: d.polygon([tuple(p) for p in t], fill=255, outline=255)
    return np.array(im) > 0

def bouche(m, r):
    from scipy import ndimage as nd
    k = np.hypot(*np.mgrid[-r:r + 1, -r:r + 1]) <= r + .3
    return nd.binary_fill_holes(nd.binary_erosion(nd.binary_dilation(m, k), k))

def contour(m):
    """plus grand contour exterieur, suivi au bord des points (coins), puis simplifie"""
    from scipy import ndimage as nd
    e, n = nd.label(m); 
    if n > 1: m = e == 1 + np.argmax(nd.sum(m, e, range(1, n + 1)))
    m = np.pad(m, 1); y, x = np.argwhere(m)[0]; dep = (x, y); pos, dirn, pts = dep, (1, 0), []
    a = lambda px, py: bool(m[py, px])
    while True:      # suivi des aretes, interieur a droite
        pts.append(pos); X, Y = pos; dx, dy = dirn
        dev = {(1, 0): ((X, Y - 1), (X, Y)), (0, 1): ((X, Y), (X - 1, Y)), (-1, 0): ((X - 1, Y), (X - 1, Y - 1)), (0, -1): ((X - 1, Y - 1), (X, Y - 1))}[dirn]
        if a(*dev[0]): dirn = (dy, -dx)
        elif not a(*dev[1]): dirn = (-dy, dx)
        else: pass
        pos = (X + dirn[0], Y + dirn[1])
        if pos == dep and len(pts) > 3: break
    return np.array(pts, float) - 1

def simplifie(P, tol):
    def dp(a, b):
        if b <= a + 1: return []
        u, v = P[a], P[b]; w = v - u; L = np.hypot(*w); q = P[a + 1:b] - u
        d = np.abs(w[0] * q[:, 1] - w[1] * q[:, 0]) / L if L > 0 else np.hypot(q[:, 0], q[:, 1]); k = int(np.argmax(d))
        return [] if d[k] <= tol else dp(a, a + 1 + k) + [a + 1 + k] + dp(a + 1 + k, b)
    sys.setrecursionlimit(9000); m = int(np.argmax(np.hypot(*(P - P[0]).T))); return P[[0] + dp(0, m) + [m] + dp(m, len(P) - 1)]

if "liste" not in sys.argv:
    N = {}
    for f in ("FUSELAGE", "CAPOT", "AILE_GAUCHE", "AILE_DROITE", "HELICE"):
        for n, T in lire(f): N.setdefault(n, []).append(T)
    N["PAREBRISE"] = [T[(T[:, :, 2].mean(1) > -3.62) & (T[:, :, 1].mean(1) > .35) & (T[:, :, 0].mean(1) < 0)] for T in N["FUSELAGE_VITRES"]]
    pieces = dict(aile_g=["AILES_G_MESH", "VOLET_G_MESH", "AILERON_G_MESH"], aile_d=["AILES_D_MESH", "VOLET_D_MESH", "AILERON_D_MESH"], fuselage=["FUSELAGE_MESH", "CAPOT_FIXE", "PORTE_G_MESH", "PORTE_D_MESH", "CONE_HELICE", "PORTE_CABINE_MESH", "PORTE_PILOTE_MESH", "PORTE_SOUTE_MESH", "ISSUE_MESH", "QUEUE_PROFONDEUR_G_MESH", "QUEUE_PROFONDEUR_D_MESH"],
                  volet_g=["VOLET_G_MESH"], volet_d=["VOLET_D_MESH"], aileron_g=["AILERON_G_MESH"], aileron_d=["AILERON_D_MESH"], prof_g=["QUEUE_PROFONDEUR_G_MESH"], prof_d=["QUEUE_PROFONDEUR_D_MESH"], parebrise=["PAREBRISE"], derive=["QUEUE_DIRECTION_MESH"], cone=["CONE_HELICE"])
    res = {}; ap = Image.new("RGB", (1400, 1200), (8, 11, 16)); dr = ImageDraw.Draw(ap)
    for k, noms in pieces.items():
        P = simplifie(contour(bouche(masque([t for n in noms for t in N[n]]), 3)), 1.1) - [700, 80]      # centimetres
        res[k] = "M" + "L".join("%d %d" % tuple(p) for p in np.round(P)) + "Z"; print("%-10s %3d points  x %5.2f %5.2f m  y %5.2f %5.2f m" % (k, len(P), P[:, 0].min() / 100, P[:, 0].max() / 100, P[:, 1].min() / 100, P[:, 1].max() / 100))
        dr.line([tuple(p + [700, 80]) for p in P] + [tuple(P[0] + [700, 80])], fill=(226, 233, 240) if k in ("aile_g", "aile_d", "fuselage") else (227, 60, 60), width=2)
    json.dump(res, open(ICI / "silhouette.json", "w"), indent=1); ap.save(ICI / "silhouette.png"); print(sum(map(len, res.values())), "caracteres")
