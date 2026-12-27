# points d'une vue calee (repere du cadre 1172 x 938) -> repere d'un compas ou T, pour plusieurs X
import sys, json, ast, numpy as np
sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src"); import cotes_train as K
B = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/travail/bas/"; CA = json.load(open(B + "cameras_bas.json")); VU = json.load(open(B + "vues_bas.json"))
def repere(P, G):
    P, G = np.array(P), np.array(G); s = (G - P) / np.linalg.norm(G - P); w = np.cross([1, 0, 0], s); E = np.eye(4); E[:3, 0], E[:3, 1], E[:3, 2], E[:3, 3] = [1, 0, 0], s, w, P; return E
MB, MH = repere(K.COMPAS_BAS_T, K.COMPAS_GENOU_T), repere(K.COMPAS_HAUT_T, K.COMPAS_GENOU_T); LOC = dict(COMPAS_BAS=MB, COMPAS_HAUT=MH)
class Vue:
    def __init__(s, v):
        s.q = VU[v]; c = CA[s.q["photo"]]; s.R, s.t, s.f, s.c = np.array(c["R"]), np.array(c["t"]), c["f"], c["c"]; s.M = K.etat(1.0, c.get("compression", 0.), c.get("braquage", 0.), 0.); s.et = (c.get("compression", 0.), c.get("braquage", 0.))
    def plein(s, u, v): k = s.q["w"] / 1172; return u * k + s.q["x0"], v * k + s.q["y0"]
    def rayon(s, g, u, v, X, L=None):
        A = np.linalg.inv(s.M[g] @ K.T2H @ (np.eye(4) if L is None else L)); u, v = s.plein(u, v); C = A[:3, :3] @ (-s.R.T @ s.t) + A[:3, 3]; d = A[:3, :3] @ (s.R.T @ np.array([(u - s.c[0]) / s.f, (v - s.c[1]) / s.f, 1.0])); return C + (X - C[0]) / d[0] * d
    def proj(s, g, P, L=None):
        A = s.M[g] @ K.T2H @ (np.eye(4) if L is None else L); h = np.atleast_2d(np.asarray(P, float)) @ A[:3, :3].T + A[:3, 3]; X = h @ s.R.T + s.t; p = X[:, :2] / X[:, 2:] * s.f + s.c; return (p - [s.q["x0"], s.q["y0"]]) * 1172 / s.q["w"]
if __name__ == "__main__" and len(sys.argv) > 3:
    V = Vue(sys.argv[1]); print("etat", V.et, "camera T", np.linalg.inv(K.T2H)[:3, :3] @ (-V.R.T @ V.t) + np.linalg.inv(K.T2H)[:3, 3]); g = sys.argv[2]; X = ast.literal_eval(sys.argv[4])
    for p in ast.literal_eval(sys.argv[3]): print(p, " | ".join("X%+.2f s %.2f w %.2f" % (x, *V.rayon(g, *p, x, LOC.get(g))[1:]) if g in LOC else "X%+.2f Y %.2f Z %.2f" % (x, *V.rayon(g, *p, x)[1:]) for x in X))
