# -*- coding: utf-8 -*-
"""Ecrit mouv_gpu_cable.py a partir des formes calculees (trace.npz, essais/range.npy). Les positions des os sont ajustees pour que la peau (melange lineaire de deux os) suive au mieux la forme calculee."""
import sys, os, importlib; W = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/"; sys.path[:0] = [W + "gpu", W + "commun", W + "travail/gpu/reunion/cable"]; os.environ.setdefault("FAMILLE", "gpu")
import numpy as np
from scipy.interpolate import CubicSpline
S_OS = np.array([0, 7, 14, 21, 27.5, 33, 37.5, 41.3, 44.8, 48.1, 51.2, 54.3, 57.4, 60.5, 63.5, 66.5, 69.5, 72.5, 75.6, 2000 / 25.4]).round(2); RB = .860
D = np.load(W + "travail/gpu/reunion/cable/trace.npz"); SUB, h = int(D["SUB"]), float(D["h"]); fixe = D["FIXE"][::SUB].copy(); K = D["K"][::2].copy(); K[0] = D["REP"]; PSI = np.degrees(D["PSI"][::2]); R = np.load(W + "travail/gpu/reunion/cable/essais/range.npy"); s = np.arange(K.shape[1]) * h; s *= S_OS[-1] / s[-1]
R = R[::2] if (len(R) - 1) % 2 == 0 else np.vstack([R[::2], R[-1]])
F = np.array([CubicSpline(s, k)(S_OS) for k in K]); P = np.array([np.interp(S_OS, s, p) for p in PSI]); fixe[-1] = F[0, 0]; F[:, 0] = F[0, 0]
def lignes(A, larg=228):
    out, l = [], ""
    for q in A.ravel():
        x = "%d" % round(float(q)); x = "0" if x == "-0" else x
        if len(l) + len(x) + 1 > larg: out.append(l); l = ""
        l += (" " if l else "") + x
    return "\n".join(out + [l])
def ecrit(F):
    t = open(W + "travail/gpu/reunion/cable/mouv_modele.py", encoding="utf-8").read()
    t = t.replace("@FIXE@", lignes(fixe * 100)).replace("@RANGE@", lignes(R * 100)).replace("@FORMES@", lignes(F * 100)).replace("@TORSION@", lignes(P * 10)).replace("@NV@", str(len(F))).replace("@NOS@", str(F.shape[1])).replace("@E0@", "%.3f, %.3f, %.3f" % tuple(D["E0"])).replace("@TE@", "%.5f, 0.0, %.5f" % (D["tE"][0], D["tE"][2])).replace("@TJ@", "%.5f, 0.0, %.5f" % (D["TJ"][0], D["TJ"][2])).replace("@SOS@", ", ".join("%g" % q for q in S_OS)).replace("@PAS@", "%.4f" % (SUB * h))
    open(W + "gpu/mouv_gpu_cable.py", "w", encoding="utf-8", newline="\n").write(t); return len(t)
n = ecrit(F); import mouv_gpu_cable as C, mouvement as M
u = np.linspace(0, S_OS[-1], 160); X0 = CubicSpline(s, K[0])(u); w = M.poids("CABLE", X0); vrai = np.array([CubicSpline(s, k)(u) for k in K]); avant = apres = 0
for tour in range(6):
    C.FORMES = F.copy()
    for i in range(1, len(F)):
        L = np.array(C.poses(i / (len(F) - 1))); Dk = L @ np.linalg.inv(np.array(C.OS_SOL)); H = np.c_[X0, np.ones(len(X0))]; Y = np.einsum("nk,kij,nj->ni", w, Dk[:, :3], H); r = vrai[i] - Y; e = np.linalg.norm(r, axis=1).max()
        if tour == 0: avant = max(avant, e)
        apres = max(apres, e) if tour == 5 else 0
        A = w[:, 1:-1]; q = np.linalg.lstsq(np.vstack([A, .15 * np.eye(A.shape[1])]), np.vstack([r, np.zeros((A.shape[1], 3))]), rcond=None)[0]; F[i, 1:-1] += .8 * q
F[:, :, 1] = np.maximum(F[:, :, 1], RB); n = ecrit(F); print("ecrit %d caracteres ; ecart de la peau a la forme calculee : %.3f in avant ajustement, %.3f apres" % (n, avant, apres))
