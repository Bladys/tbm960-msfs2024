# projection de points de l'aile (avec leur groupe et un etat) dans une photo calee
import sys, json; sys.path[:0] = [r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/commun", r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile"]
import numpy as np, cotes_aile as G, chemin, famille as FA, mouvement as K
B = r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/gauchissement/"
def cam(n): return json.load(open(B + n))
def proj(c, P): q = (np.atleast_2d(np.asarray(P, float)) - np.array(c["pos"])) @ np.array(c["R"]).T; return np.stack([c["w"] / 2 + c["f"] * q[:, 0] / q[:, 2], c["h"] / 2 + c["f"] * q[:, 1] / q[:, 2]], 1)
def y(x, a, f): return float((G.y_haut if f == "h" else G.y_bas)(x, a))
def place(P, os_, **et): m = K.etat(**et)[os_]; return np.asarray(P, float) @ m[:3, :3].T + m[:3, 3]
