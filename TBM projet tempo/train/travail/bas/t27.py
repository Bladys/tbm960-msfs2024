import sys, json, numpy as np
sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src"); import cotes_train as K
B = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/travail/bas/"; c = json.load(open(B + "cameras_bas.json"))["nd"]; R, t = np.array(c["R"]), np.array(c["t"]); f = c["f"]; M = K.etat(1.0, c["compression"], c["braquage"], 0); H2T = np.linalg.inv(np.array(K.T2H))
import importlib.util
def repere(P, G):
    P, G = np.array(P), np.array(G); s = (G - P) / np.linalg.norm(G - P); w = np.cross([1, 0, 0], s); E = np.eye(4); E[:3, 0], E[:3, 1], E[:3, 2], E[:3, 3] = [1, 0, 0], s, w, P; return E
MB, MH = repere(K.COMPAS_BAS_T, K.COMPAS_GENOU_T), repere(K.COMPAS_HAUT_T, K.COMPAS_GENOU_T)
def rayon(g, u, v, X, L=np.eye(4)):
    """point du plan x = X du repere L, pris dans le groupe g, vu au pixel (u, v)"""
    A = np.linalg.inv(M[g] @ K.T2H @ L); C = A[:3, :3] @ (-R.T @ t) + A[:3, 3]; d = A[:3, :3] @ (R.T @ np.array([(u - 640) / f, (v - 360) / f, 1.0])); k = (X - C[0]) / d[0]; return C + k * d
P = [(242, 434), (222, 441), (216, 452), (226, 462), (242, 474), (256, 470), (270, 476), (290, 470), (318, 467), (345, 476), (380, 484), (410, 484), (425, 490), (434, 503), (437, 520), (433, 540), (424, 551), (415, 570), (402, 590), (392, 605), (386, 616)]
print("compas bas (x, s, w), selon X"); 
for p in P: print(p, " ".join("X%+.1f s %.2f w %.2f |" % (X, *rayon("COMPAS_BAS", *p, X, MB)[1:]) for X in (-1.45, -1.0, -.5, 0)), " T fourche X0: Y %.2f Z %.2f" % tuple(rayon("COULISSANT", *p, 0.0)[1:]))
