# projette des points H dans une photo calée ; écart entre le modèle et la photo
import sys, json, os; sys.dont_write_bytecode = True
sys.path[:0] = ["C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile", "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/commun"]
import numpy as np, cotes_aile as G
U = os.path.dirname(os.path.abspath(__file__)); C = json.load(open(U + "/cams.json")); DEC = {"hegm": (0, .02, -.47), "eb554": (0, .21, -.45), "n694": (0, .21, -.45), "a980": (0, .21, -.45), "n850b": (0, 0, 0)}
def proj(n, P):
    c = C[n]; R = np.array(c["R"]); pos = np.array(c["pos"]) + np.array(DEC.get(n, (0, 0, 0))); q = (np.atleast_2d(P) - pos) @ R.T; return np.stack([c["cx"] + c["f"] * q[:, 0] / q[:, 2], c["cy"] + c["f"] * q[:, 1] / q[:, 2]], 1), q[:, 2]
if __name__ == "__main__":
    yb = lambda x, a: float(np.ravel(G.y_bas(np.array([x]), np.array([a])))[0])
    A = G.AMARRAGE; M = G.MISE_A_L_AIR; O = G.OAT; P = G.PITOT
    L = {"amarrage av haut": (A["x"], yb(A["x"], A["a"] + A["l"] / 2), A["a"] + A["l"] / 2), "amarrage ar haut": (A["x"], yb(A["x"], A["a"] - A["l"] / 2), A["a"] - A["l"] / 2), "amarrage bas": (A["x"], yb(A["x"], A["a"]) - A["h"], A["a"]),
         "event pointe": (M["x"], yb(M["x"], M["a"][0]), M["a"][0]), "event arriere": (M["x"], yb(M["x"], M["a"][1]), M["a"][1]), "event bas arriere": (M["x"], yb(M["x"], M["a"][1]) - M["h"], M["a"][1]),
         "event2 pointe": (206.15, yb(206.15, -151.05), -151.05), "event2 arriere": (206.15, yb(206.15, -154.55), -154.55), "oat pied": (O["x"], yb(O["x"], O["a"]), O["a"]), "oat bout": (O["x"], yb(O["x"], O["a"]) - O["h"], O["a"]), "pitot": (P["x"], yb(P["x"], P["a"]) - P["sous_peau"], P["bout"])}
    for n in sys.argv[1:] or ["eb554"]:
        for k, v in L.items(): p, z = proj(n, v); print(n, k, np.round(v, 2), "-> px", np.round(p[0], 1), "prof %.0f in, %.2f px/in" % (z[0], C[n]["f"] / z[0]))
