# bouchon d'huile a la fin de son animation : jour ou traversee avec les pieces voisines
import sys; sys.path.insert(0, r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/revue3/travail_dehors")
from gltf import *; from scipy.spatial import cKDTree
m = M("TBM960_MOTEUR_LOD0"); g = m.g; an = [a for a in g["animations"] if "BOUCHON" in a["name"]]; print([a["name"] for a in an]); par = {c: i for i, n in enumerate(g["nodes"]) for c in n.get("children", [])}
def loc(n, over={}):
    t, r, s = (np.array(over.get(k, n.get(k, d)), float) for k, d in (("translation", [0, 0, 0]), ("rotation", [0, 0, 0, 1]), ("scale", [1, 1, 1]))); x, y, z, w = r; R = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]); A = np.eye(4); A[:3, :3] = R * s; A[:3, 3] = t
    return np.array(n["matrix"], float).reshape(4, 4).T if "matrix" in n else A
def monde(i, ov):
    A = np.eye(4)
    while i is not None: A = loc(g["nodes"][i], ov.get(i, {})) @ A; i = par.get(i)
    return A
def pose(u):
    ov = {}
    for a in an:
        for c in a["channels"]:
            s = a["samplers"][c["sampler"]]; T_, V = m.acc(s["input"]).ravel(), m.acc(s["output"]).astype(float); t = T_[0] + u * (T_[-1] - T_[0]); k = min(max(int(np.searchsorted(T_, t)), 1), len(T_) - 1); f = (t - T_[k - 1]) / max(T_[k] - T_[k - 1], 1e-9); q = V[k - 1] * (1 - f) + V[k] * f; ov.setdefault(c["target"]["node"], {})[c["target"]["path"]] = q / np.linalg.norm(q) if c["target"]["path"] == "rotation" else q
    return ov
def nuage(i, ov, n, zone=None):
    R = []; A_ = monde(i, ov); rng = np.random.default_rng(0)
    for p in g["meshes"][g["nodes"][i]["mesh"]]["primitives"]:
        v = m.acc(p["attributes"]["POSITION"]).astype(float); w = (v @ A_[:3, :3].T + A_[:3, 3]) / .0254; t = w[m.acc(p["indices"]).ravel().astype(np.int64).reshape(-1, 3)]
        if zone is not None: c = t.mean(1); t = t[(np.abs(c - zone[0]) < zone[1]).all(1)]
        if not len(t): continue
        ar = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1); j = rng.choice(len(t), n, p=ar / ar.sum()); a, b = rng.random(n), rng.random(n); s = a + b > 1; a[s], b[s] = 1 - a[s], 1 - b[s]; fn = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); fn /= np.maximum(np.linalg.norm(fn, axis=1, keepdims=True), 1e-12); R.append(np.c_[t[j, 0] * (1 - a - b)[:, None] + t[j, 1] * a[:, None] + t[j, 2] * b[:, None], fn[j]])
    return np.concatenate(R) if R else np.zeros((0, 6))
B = [i for i, n in enumerate(g["nodes"]) if "mesh" in n and "BOUCHON_HUILE" in n["name"]]; print([g["nodes"][i]["name"] for i in B])
for u in (0, .25, .5, .7, .8, .9, .95, 1):
    ov = pose(u); X = np.concatenate([nuage(i, ov, 6000) for i in B]); c = X[:, :3].mean(0); L = []
    for i, n in enumerate(g["nodes"]):
        if "mesh" not in n or i in B: continue
        Y = nuage(i, {}, 60000, (c, 3.0))
        if len(Y): d, k = cKDTree(Y[:, :3]).query(X[:, :3]); s = np.einsum("ij,ij->i", X[:, :3] - Y[k, :3], Y[k, 3:]); L.append((round(float(d.min()), 3), n["name"], "enfonce au plus %.2f po, %.1f %% des points" % (max(0, -s[d < .6].min()) if (d < .6).any() else 0, 100 * ((s < -.03) & (d < .6)).mean())))
    print("u %.2f" % u, "boite", X[:, :3].min(0).round(2), X[:, :3].max(0).round(2), sorted(L)[:4])
