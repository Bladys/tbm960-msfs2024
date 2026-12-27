import numpy as np, sys, json
from gl import G
I = .0254
def monde(g):
    J = g.j["nodes"]; par = {c: i for i, n in enumerate(J) for c in n.get("children", [])}
    def M(i):
        n = J[i]
        if "matrix" in n: m = np.array(n["matrix"], float).reshape(4, 4).T
        else:
            m = np.eye(4); q = n.get("rotation", [0, 0, 0, 1]); x, y, z, w = q; R = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]); m[:3, :3] = R * np.array(n.get("scale", [1, 1, 1])); m[:3, 3] = n.get("translation", [0, 0, 0])
        return M(par[i]) @ m if i in par else m
    return M
def lis(f):
    g = G(f); M = monde(g); out = []
    for i, n in enumerate(g.j["nodes"]):
        if "mesh" not in n: continue
        W = M(i)
        for p in g.j["meshes"][n["mesh"]]["primitives"]:
            a = p["attributes"]; P = g.acc(a["POSITION"]).astype(float); N = g.acc(a["NORMAL"]).astype(float); N /= np.maximum(np.linalg.norm(N, axis=1), 1e-9)[:, None]; F = g.acc(p["indices"]).reshape(-1, 3).astype(int); P = (P @ W[:3, :3].T + W[:3, 3]) / I; N = N @ W[:3, :3].T
            out.append((n["name"], g.j["materials"][p["material"]]["name"], P, N, F, g.acc(a["TEXCOORD_0"])))
    return out
if __name__ == "__main__":
    for f in sys.argv[1:]:
        print("=====", f)
        for nom, mat, P, N, F, U in lis(f):
            a, b, c = P[F[:, 0]], P[F[:, 1]], P[F[:, 2]]; X = np.cross(b - a, c - a); A = np.linalg.norm(X, axis=1) / 2; X /= np.maximum(2 * A, 1e-12)[:, None]; d = np.einsum("ij,ikj->ik", X, N[F]); mi = d.min(1); mo = d.mean(1)
            bad = (mi < .35) & (A > .002); inv = (mo < 0) & (A > .002)
            print("%-22s %-20s tri %6d  aire %8.0f  faces a normale fausse %5d aire %7.2f  | retournees %4d aire %6.2f" % (nom, mat, len(F), A.sum(), bad.sum(), A[bad].sum(), inv.sum(), A[inv].sum()))
            if bad.any():
                C = (a + b + c)[bad] / 3; k = np.round(C / 6).astype(int); u, w = np.unique(k, axis=0, return_inverse=True); w = w.ravel(); S = np.bincount(w, A[bad]); o = np.argsort(-S)[:7]
                print("      " + " | ".join("%.1f in2 vers (%.0f,%.0f,%.0f) n%d" % (S[q], *C[w == q].mean(0), (w == q).sum()) for q in o))
