# contour lisse de la glace : courbe fermee reguliere au mieux des releves N2PD (83 px/in) et N960DH (19 px/in), en (q, v) ; rayons de courbure mesures dans l'espace (courbure geodesique)
import sys, json; sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/ailerons2/outils")
import numpy as np, surf_saumon as SS
from mes_fen import M, T, U, PH, proj, densifie
from scipy.interpolate import CubicSpline
from scipy.optimize import least_squares
R = json.load(open(U + "outils/fen_releve.json")); C0 = np.array(R["C"])
def X3(P): return M.pt(P[:, 0], P[:, 1])
def rayons(P):
    """rayon de courbure geodesique (in) le long d'un contour ferme (q, v) ; signe + : convexe vu de l'exterieur"""
    X = X3(P); N = M.nm(P[:, 0], P[:, 1]); a, b = np.roll(X, 1, 0), np.roll(X, -1, 0); d1, d2 = X - a, b - X; l1, l2 = np.linalg.norm(d1, axis=1), np.linalg.norm(d2, axis=1); t1, t2 = d1 / l1[:, None], d2 / l2[:, None]; k = (np.cross(t1, t2) * N).sum(1) / ((l1 + l2) / 2); s = np.sign(np.sum(k * (l1 + l2) / 2)); return k * s
def courbe_lisse(P, sig):
    """filtre gaussien ferme (sig en pouces le long du contour 3D), sans retrait : deux passes (P + (P - LP))"""
    X = X3(P); l = np.linalg.norm(np.roll(X, -1, 0) - X, axis=1).mean(); n = len(P); k = np.fft.fftfreq(n) * n; g = np.exp(-2 * (np.pi * k * sig / l / n) ** 2); g = 1 - (1 - g) ** 2; z = np.fft.ifft(np.fft.fft(P[:, 0] + 1j * P[:, 1]) * g); return np.stack([z.real, z.imag], 1)
def resume(nom, P):
    k = rayons(P); q, v = P[:, 0], P[:, 1]; e = q > 244.3; i = int(np.argmax(np.where(e, k, -9))); b = (q < 237.6) & (v > .5); j = int(np.argmax(np.where(b, k, -9))); h = (q < 237.6) & (v < -.8); m = int(np.argmax(np.where(h, k, -9)))
    print("%-22s bout exterieur : rayon mini %.2f in en (%.2f, %.2f) ; coin bas interieur : %.2f in en (%.2f, %.2f) ; haut interieur : %.2f in en (%.2f, %.2f) ; mini partout %.2f" % (nom, 1 / k[i], *P[i], 1 / k[j], *P[j], 1 / k[m], *P[m], 1 / np.abs(k).max()))
if __name__ == "__main__":
    resume("FEN actuel", densifie(M.FEN, .12)); resume("FEN actuel, lisse .25", courbe_lisse(densifie(M.FEN, .12), .25))
    A, B = np.array(R["n2pd"]["qv"]), np.array(R["n960dh"]["qv"]); 
    for s in (.25, .4): resume("N2PD lisse %.2f" % s, courbe_lisse(A, s)); resume("N960DH lisse %.2f" % s, courbe_lisse(B, s + .15))
    d = A - B; o = np.argsort(np.arctan2(C0[:, 1], C0[:, 0] - 240)); print("ecart N2PD - N960DH (q, v), moyenne", d.mean(0).round(3), "abs", np.abs(d).mean(0).round(3)); 
    for i in range(0, len(C0), 9): print("%3d FEN (%.2f, %.2f)  N2PD (%.2f, %.2f)  N960DH (%.2f, %.2f)  HAHF (%.2f, %.2f)" % (i, *C0[i], *A[i], *B[i], *np.array(R["hahf651"]["qv"])[i]))
