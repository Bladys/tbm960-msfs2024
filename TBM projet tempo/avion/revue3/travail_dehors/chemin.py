# trajet du bouchon contre la porte gauche ouverte, le capot fixe et le moteur, pas a pas
import sys; sys.path.insert(0, r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/revue3/travail_dehors")
from gltf import *; from scipy.spatial import cKDTree
def loc(n, over={}):
    t, r, s = (np.array(over.get(k, n.get(k, d)), float) for k, d in (("translation", [0, 0, 0]), ("rotation", [0, 0, 0, 1]), ("scale", [1, 1, 1]))); x, y, z, w = r; R = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]); A = np.eye(4); A[:3, :3] = R * s; A[:3, 3] = t
    return np.array(n["matrix"], float).reshape(4, 4).T if "matrix" in n else A
class G:
    def __init__(s, f): s.m = M(f); s.g = s.m.g; s.par = {c: i for i, n in enumerate(s.g["nodes"]) for c in n.get("children", [])}
    def monde(s, i, ov):
        A = np.eye(4)
        while i is not None: A = loc(s.g["nodes"][i], ov.get(i, {})) @ A; i = s.par.get(i)
        return A
    def pose(s, nom, u):
        ov = {}
        for a in s.g["animations"]:
            if a["name"] != nom: continue
            for c in a["channels"]:
                q_ = a["samplers"][c["sampler"]]; T_, V = s.m.acc(q_["input"]).ravel(), s.m.acc(q_["output"]).astype(float); t = T_[0] + u * (T_[-1] - T_[0]); k = min(max(int(np.searchsorted(T_, t)), 1), len(T_) - 1); f = (t - T_[k - 1]) / max(T_[k] - T_[k - 1], 1e-9); q = V[k - 1] * (1 - f) + V[k] * f; ov.setdefault(c["target"]["node"], {})[c["target"]["path"]] = q / np.linalg.norm(q) if c["target"]["path"] == "rotation" else q
        return ov
    def nuage(s, i, ov, dens):
        R = []; A_ = s.monde(i, ov); rng = np.random.default_rng(0)
        for p in s.g["meshes"][s.g["nodes"][i]["mesh"]]["primitives"]:
            v = s.m.acc(p["attributes"]["POSITION"]).astype(float); w = (v @ A_[:3, :3].T + A_[:3, 3]) / .0254; t = w[s.m.acc(p["indices"]).ravel().astype(np.int64).reshape(-1, 3)]; ar = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1); n = int(min(ar.sum() / 2 * dens, 400000)) + 50; j = rng.choice(len(t), n, p=ar / ar.sum()); a, b = rng.random(n), rng.random(n); q = a + b > 1; a[q], b[q] = 1 - a[q], 1 - b[q]; R.append(t[j, 0] * (1 - a - b)[:, None] + t[j, 1] * a[:, None] + t[j, 2] * b[:, None])
        return np.concatenate(R)
C, E = G("TBM960_CAPOT_LOD0"), G("TBM960_MOTEUR_LOD0"); ov = {**C.pose("CAPOT_PORTE_G", 1), **C.pose("CAPOT_PORTE_D", 1)}
T = {n["name"]: cKDTree(C.nuage(i, ov, 60)) for i, n in enumerate(C.g["nodes"]) if "mesh" in n}; T.update({n["name"]: cKDTree(E.nuage(i, {}, 60)) for i, n in enumerate(E.g["nodes"]) if "mesh" in n and "BOUCHON_HUILE" not in n["name"]})
b = [i for i, n in enumerate(E.g["nodes"]) if n["name"] == "BOUCHON_HUILE_MESH"][0]
for u in np.r_[0, np.arange(.30, 1.001, .025)]:
    X = E.nuage(b, E.pose("MOTEUR_BOUCHON_HUILE", u), 200); L = sorted((round(float(t.query(X)[0].min()), 2), n) for n, t in T.items()); print("u %.3f centre" % u, X.mean(0).round(1), L[:3])
