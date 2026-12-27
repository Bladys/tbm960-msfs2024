# rayc.py camera(face|face4) Z,Z.. x,y .. : comme rayt.py, camera au choix ; ajoute la correction qui remet le pivot inferieur (Y 8,875) en place
import sys, json, numpy as np
A = sys.argv[1:]; sys.argv = sys.argv[:1]
sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/travail/bas/"); import t31 as T
if A[0] != "face":
    c = json.load(open(T.B + "cam_%s.json" % A[0])); T.CA["face"] = c
V = T.Vue("a08_f"); g = "COULISSANT"; E = np.linalg.inv(V.M[g] @ T.K.T2H); C = E[:3, :3] @ (-V.R.T @ V.t) + E[:3, 3]
def point(u, v, z):
    p = V.plein(u, v); d = E[:3, :3] @ (V.R.T @ np.array([(p[0] - V.c[0]) / V.f, (p[1] - V.c[1]) / V.f, 1.0])); return C + (z - C[2]) / d[2] * d
print("camera", A[0], np.round(C, 2), "etat", V.et)
for nom, P in (("pastilles", [(-1.555, 8.875 + .25, 2.47 + .56), (1.555, 8.875 + .25, 2.47 + .56)]), ("fenetre bas", [(-.3, 8.74, 3.085), (.3, 8.74, 3.085)]), ("fenetre haut", [(-.3, 9.28, 2.96), (.3, 9.28, 2.96)]), ("pied bas", [(-1.5, 8.29, 2.35), (1.5, 8.29, 2.35)])): print("  projection", nom, np.round(V.proj(g, np.array(P)), 1).tolist())
Z = [float(q) for q in A[1].split(",")]
for q in A[2:]:
    u, v = (float(k) for k in q.split(",")); print("  %-10s" % q, " ".join("Z%.2f:(%.3f, %.3f)" % (z, *point(u, v, z)[:2]) for z in Z))
