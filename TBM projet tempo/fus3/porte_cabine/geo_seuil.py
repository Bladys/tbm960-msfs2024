# coupes calculees : contour bas, normale, ancien contour, ancienne bande noire, axe d'escalier ferme, proposition de seuil
import sys; sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fus3/porte_cabine/src")
import numpy as np, cotes_fuselage as F, surface_fuselage as S, tolerie as T
np.set_printoptions(precision=2, suppress=True)
k, C = F.contour("cabine"); C = T.au_long(C, np.linspace(0, T.longueur(C)[-1], 2400)); P = k.point(C); N = k.normale(C); m = (P[:, 1] < -17) & (P[:, 2] < -198) & (P[:, 2] > -238); P, N = P[m], N[m]; o = np.argsort(P[:, 2]); P, N = P[o], N[o]
A = np.array([-199, -201, -205, -207.7, -211, -215, -218.6, -221.7, -227, -232.8, -236.])
b = np.stack([np.interp(A, P[:, 2], P[:, i]) for i in (0, 1)], 1); n = np.stack([np.interp(A, P[:, 2], N[:, i]) for i in (0, 1)], 1); n /= np.linalg.norm(n, axis=1)[:, None]; t = np.stack([-n[:, 1], n[:, 0]], 1); t *= np.sign(t[:, 1])[:, None]
y_old = np.interp(A, [-239.3, -195.75], [-17.7, -17.0]); xo = S.flanc(y_old, A, 1)[:, 0]
print("a      contour(x,y)      normale ext.      tangente haut     ancien bas (x,y)   X_plancher")
for i, a in enumerate(A): print("%.1f" % a, b[i], n[i], t[i], (round(float(xo[i]), 2), round(float(y_old[i]), 2)), round(float(F.X_PLANCHER(a)), 2), "allonge le long de la peau %.2f" % np.hypot(*(b[i] - (xo[i], y_old[i]))))
