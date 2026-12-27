# valeurs de l'ancien contour a figer (bord bas de la bande noire lue sur les photos porte ouverte), et hauteur de l'axe de charniere
import sys; sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fus3/porte_cabine/src")
import numpy as np, cotes_fuselage as F, surface_fuselage as S, tolerie as T
np.set_printoptions(precision=3, suppress=True)
O = [("y", -17.7, -239.3, 3.3), ("y", -17.0, -195.75, 3.1)]
k = T.Carte(75); D = F._CABINE; V = [(g, v, a, r) for g, v, a, r in D]; V[6] = O[0]; V[7] = O[1]
Q = np.array([(float(k.u(S.theta_x(v, a), a)) if g == "x" else float(k.u(S.theta_y(v, a, 1), a)), a) for g, v, a, _ in V]); C = np.array(T.arrondi(Q, [r for *_, r in V], .3)); C = T.direct(C) if hasattr(T, "direct") else C
L = T.longueur(C); C = T.au_long(C, np.linspace(0, L[-1], 1201)[:-1]); W = T._dehors(C); W /= np.linalg.norm(W, axis=1)[:, None]; P = k.point(C - .20 * W, np.full(len(C), -.72)); m = (W[:, 0] < -.9) & (P[:, 1] < -14); P = P[m]; P = P[np.argsort(P[:, 2])]
A = np.array([-238.2, -236.5, -235, -232.8, -230, -227, -224, -221.7, -218, -215, -211, -207.7, -204, -201, -199.5, -198.5]); print("ancien b0 :"); print("_AB0 =", A.tolist()); print("x", np.round(np.interp(A, P[:, 2], P[:, 0]), 2).tolist()); print("y", np.round(np.interp(A, P[:, 2], P[:, 1]), 2).tolist())
a = np.array([-192.94, -196, -199.4, -200.7, -207, -215, -225, -232, -236.5, -237.7, -242.9]); A0, B0, _ = F.AXES["PORTE_CABINE"]; A0, B0 = np.array(A0), np.array(B0); Ox = A0 + (B0 - A0) * ((a - A0[2]) / (B0[2] - A0[2]))[:, None]; th = S.theta_x(Ox[:, 0], a); q = S.point(th, a); n = S.normale(th, a); print("h axe", np.stack([a, ((Ox - q) * n).sum(1)], 1))
