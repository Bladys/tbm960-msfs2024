import sys, numpy as np
W = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/"; sys.path[:0] = [W + "commun", W + "gpu"]
import pieces_gpu_cable as P
def cr(tr, S):
    X, T, N = tr.rep(S); B = np.cross(T, N); out = []
    for i in range(len(S) - 1):
        pl = np.degrees(np.arccos(np.clip(T[i] @ T[i + 1], -1, 1))); t = T[i] + T[i + 1]; t /= np.linalg.norm(t); f = lambda n: (n - (n @ t) * t) / np.linalg.norm(n - (n @ t) * t); a, b = f(N[i]), f(N[i + 1]); out.append((S[i], S[i + 1] - S[i], pl, np.degrees(np.arctan2(np.cross(a, b) @ t, a @ b))))
    return np.array(out)
S = P.anneaux(P.SOL, -1.6, P.S_J, 9.3, 7.0, forces=[9.6, 15.4]); print("VRILLE fixe", len(S), "anneaux ; (abscisse, longueur, pliure, vrille)"); [print("VRILLE  %6.1f %5.2f %5.1f %6.1f" % tuple(r)) for r in cr(P.SOL, S)[:14]]
print("VRILLE fixe, suite : vrille max", abs(cr(P.SOL, S)[14:, 3]).max())
