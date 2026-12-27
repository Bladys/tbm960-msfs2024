# rayon.py : ligne de vue d'un point d'une vue (fractions du cadre), coupee par un plan w = const d'un compas ; resultat dans le repere du compas et dans T
import sys, json, numpy as np
W = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/"; sys.path.insert(0, W + "src")
import cotes_train as K
B = W + "travail/bas/"; C = json.load(open(B + "cameras_bas.json")); V = json.load(open(B + "vues_bas.json"))
def norme(v): return v / np.linalg.norm(v)
def rep(P, G):
    P, G = np.array(P, float), np.array(G, float); s = norme(G - P); w = np.array([0, -s[2], s[1]]); x = np.array([1.0, 0, 0]); M = np.eye(4); M[:3, 0] = x; M[:3, 1] = s; M[:3, 2] = np.cross(x, s); M[:3, 3] = P; return M
MB, MH = rep(K.COMPAS_BAS_T, K.COMPAS_GENOU_T), rep(K.COMPAS_HAUT_T, K.COMPAS_GENOU_T)
T2H = np.array(K.T2H); H2T = np.linalg.inv(T2H)
def ligne(v, fx, fy):
    q = V[v]; c = C[q["photo"]]; W0, H0 = 1172, 938; k = q["w"] / W0; u = q["x0"] + fx * q["w"]; w = q["y0"] + fy * H0 * k; R = np.array(c["R"]); t = np.array(c["t"]); d = R.T @ np.array([(u - c["c"][0]) / c["f"], (w - c["c"][1]) / c["f"], 1.0]); return -R.T @ t, d, c
def groupe(g, c): return np.array(K.etat(1.0, c.get("compression", 0.), c.get("braquage", 0.), 0.)[g])
def coupe(v, fx, fy, g, M, n, k):
    """Point de la ligne de vue ou la coordonnee n (0, 1, 2) du repere M du groupe g vaut k."""
    o, d, c = ligne(v, fx, fy); A = np.linalg.inv(groupe(g, c) @ T2H @ M); a = A @ np.array([*o, 1]); b = A @ np.array([*d, 0]); s = (k - a[n]) / b[n]; return (a + s * b)[:3]
def image(v, g, M, p):
    q = V[v]; c = C[q["photo"]]; R = np.array(c["R"]); t = np.array(c["t"]); x = R @ (groupe(g, c) @ T2H @ M @ np.array([*p, 1.0]))[:3] + t; u = c["f"] * x[0] / x[2] + c["c"][0]; w = c["f"] * x[1] / x[2] + c["c"][1]; return (u - q["x0"]) / q["w"], (w - q["y0"]) / (q["w"] * 938 / 1172)
