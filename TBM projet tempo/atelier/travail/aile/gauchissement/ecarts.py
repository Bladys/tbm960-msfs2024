# ecarts entre points du modele et pixels releves, traduits en decalage le long de l'aile (x) et en corde (a) : u - U = Jx dx + Ja da sur la peau
import sys, json; sys.path[:0] = [r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/commun", r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile"]
import numpy as np, cotes_aile as G
C = json.load(open(sys.argv[1])); L = json.load(open(sys.argv[2], encoding="utf-8")); R, pos, f, W, H = np.array(C["R"]), np.array(C["pos"]), C["f"], C["w"], C["h"]
def proj(X): q = (np.atleast_2d(X) - pos) @ R.T; return np.stack([W / 2 + f * q[:, 0] / q[:, 2], H / 2 + f * q[:, 1] / q[:, 2]], 1)
def P(x, a, face): return np.array([x, float((G.y_haut if face == "h" else G.y_bas)(abs(x), a)) if isinstance(face, str) else face, a])
for nom, (x, a, face), U in L:
    p = P(x, a, face); u = proj(p)[0]; J = np.stack([proj(P(x + .1, a, face))[0] - u, proj(P(x, a + .1, face))[0] - u], 1) / .1; d = np.linalg.solve(J, np.array(U) - u); s = 1 if x > 0 else -1
    print("%-34s modele (%7.1f %7.1f) photo (%7.1f %7.1f) | la photo est a %+5.1f mm vers le bout d'aile, %+5.1f mm vers l'avant" % (nom, *u, *U, d[0] * s * 25.4, d[1] * 25.4))
