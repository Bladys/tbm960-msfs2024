import sys, numpy as np
sys.dont_write_bytecode = True; sys.path[:0] = [sys.argv[1], sys.argv[1] + "/.."]
import cotes_fuselage as F, mouv_fus_porte_pilote as MV
P1 = F.matrice(*F.AXES["PORTE_PILOTE"]); z = np.load("refonte/porte_pilote/outils/cameras/c330.npz"); Rf = z["R"] @ P1[:3, :3].T; of = P1[:3, :3] @ z["pos"] + P1[:3, 3]; f, cx, cy = (float(z[k]) for k in ("f", "cx", "cy"))
def px(P): X = (np.atleast_2d(P) - of) @ Rf.T; return np.stack([cx + f * X[:, 0] / X[:, 2], cy + f * X[:, 1] / X[:, 2]], 1)
A0, u = np.asarray(F.AXES["PORTE_PILOTE"][0], float), None; ax = np.asarray(F.AXES["PORTE_PILOTE"][1], float) - A0; ax /= np.linalg.norm(ax); print("axe", ax.round(3), "porte ouverte : camera", of.round(1))
for A in ((23.40, -4.08, -116.45), (23.40, -4.08, -116.60), (23.7, -4.08, -116.45)):
    for B in ((24.10, -3.97, -117.05), (24.26, -3.98, -117.06), (23.9, -3.99, -117.0)):
        A, B = np.array(A), np.array(B); B1 = F.applique(P1, B[None])[0]; Ai = F.applique(np.linalg.inv(P1), A[None])[0]; d0, d1 = B - A, B1 - A; da, db = A - B, Ai - B
        print("A", A, "B", B, "ferme %.2f ouvert %.2f" % (np.linalg.norm(d0), np.linalg.norm(d1)), "photo A", px(A)[0].round(0), "B", px(B1)[0].round(0), " angle dans la porte %.0f" % np.degrees(np.arccos(da @ db / np.linalg.norm(da) / np.linalg.norm(db))), "dir ouverte dans la porte", (db / np.linalg.norm(db)).round(2), "fermee", (da / np.linalg.norm(da)).round(2))
A, B = np.array((23.40, -4.08, -116.45)), np.array((24.10, -3.97, -117.05))
for t in np.linspace(0, 1, 11): P = F.matrice(*F.AXES["PORTE_PILOTE"][:2], F.AXES["PORTE_PILOTE"][2] * t); b = F.applique(P, B[None])[0]; Ai = F.applique(np.linalg.inv(P), A[None])[0]; v = (Ai - B) / np.linalg.norm(Ai - B); print("%.1f" % t, "longueur %.2f" % np.linalg.norm(b - A), "dans la porte : vers le cadre", v.round(2), " dans le cadre : vers la porte", ((b - A) / np.linalg.norm(b - A)).round(2))
