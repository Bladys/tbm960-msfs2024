import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/pause_2412/retour_2512")
from scene import *
def pts(m, motif, temps=None):
    return np.concatenate([X for n, k, ma, X, I in Modele(P + "model/TBM960_%s_LOD0.gltf" % m).morceaux(temps) if motif in n and "COL" not in n])
def ext(nom, X, f): k = np.argmax(f(X)); print("%-34s %s" % (nom, np.round(X[k], 3)))
H = pts("HELICE", ""); ext("pointe du cone", H, lambda X: X[:, 2] - 9 * (np.hypot(X[:, 0], X[:, 1]) > .25))
D = pts("FUSELAGE", "QUEUE_DIRECTION_MESH"); ext("derive haut arriere", D, lambda X: X[:, 1] - .8 * X[:, 2]); 
F = pts("FUSELAGE", "FUSELAGE_MESH"); ext("derive haut avant (fixe)", F, lambda X: X[:, 1] * 3 + X[:, 2])
Q = pts("FUSELAGE", "QUEUE_PROFONDEUR_G_MESH"); ext("stab bout arriere", Q, lambda X: X[:, 0] - X[:, 2] * .8)
G = F[(F[:, 0] > 1.5)]; ext("stab bout avant", G, lambda X: X[:, 0] + X[:, 2]); 
V = F[(F[:, 1] < 0) & (F[:, 2] < -7) & (F[:, 0] > 0)]; ext("quille arriere bas", V, lambda X: -X[:, 2] - 2.5 * X[:, 1]); ext("quille avant bas", V, lambda X: X[:, 2] - 2.5 * X[:, 1]); ext("quille arriere haut", V, lambda X: -X[:, 2] + .5 * X[:, 1])
A = pts("AILE_GAUCHE", ""); ext("nacelle radar pointe", A[(A[:, 0] > 3)], lambda X: X[:, 2]); ext("winglet haut arriere", A, lambda X: X[:, 1] * 3 - X[:, 2]); ext("winglet haut avant", A, lambda X: X[:, 1] * 3 + X[:, 2]); ext("bout d'aile avant", A[A[:, 0] > 6.0], lambda X: X[:, 2]); ext("bout d'aile max x", A, lambda X: X[:, 0])
for n in ("VITRE_HUBLOT_F1", "VITRE_HUBLOT_F2"): X = pts("FUSELAGE", n); print("%-34s %s" % (n + " centre", np.round((X.min(0) + X.max(0)) / 2, 3)))
E = pts("FUSELAGE", "ESC_MARCHE_BAS_MESH", dict(PORTE_CABINE=6.67)); ext("escalier bas arriere", E, lambda X: X[:, 0] - X[:, 2] - X[:, 1]); ext("escalier bas avant", E, lambda X: X[:, 0] + X[:, 2] - X[:, 1])
R = pts("TRAIN", "ROUE") if True else None; print("roue avant", np.round((R.min(0) + R.max(0)) / 2, 3), np.round(R.min(0), 3), np.round(R.max(0), 3))
R = pts("TRAIN_GAUCHE", "ROUE"); print("roue gauche", np.round((R.min(0) + R.max(0)) / 2, 3), np.round(R.min(0), 3))
C = pts("FUSELAGE", "PORTE_CABINE_MESH", dict(PORTE_CABINE=6.67)); print("porte cabine ouverte", np.round(C.min(0), 3), np.round(C.max(0), 3)); ext("  coin haut avant", C, lambda X: X[:, 1] + X[:, 0]); ext("  coin arriere", C, lambda X: X[:, 1] + X[:, 0] - 3 * X[:, 2])
C = pts("FUSELAGE", "PORTE_PILOTE_MESH", dict(PORTE_PILOTE=5.33)); print("porte pilote ouverte", np.round(C.min(0), 3), np.round(C.max(0), 3))
X = F[(F[:, 1] > .85) & (F[:, 2] > -9)]; print("haut du fuselage", np.round(X.max(0), 3))
