import sys, os
sys.dont_write_bytecode = True
R = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")); SF = os.path.join(R, "avion", "src", "fuselage"); os.environ["PP_CACHE"] = "1"
for p in (os.path.join(R, "avion", "src"), SF): sys.path.insert(0, p)
import numpy as np, pieces_fus_porte_pilote as M, cotes_fuselage as F
MV = M.MV; n = M._n; M.trous_()
import os as _o
FEN = {"PP_PENE_AR": ((18.85, 22.75, -146.435), (.64, .34, .69)), "PP_PENE_AV": ((17.0, 16.2, -121.2), (1.0, 0, 0)), "PP_PENE_HAUT": (tuple(np.array([18.29, 24.49, -131.85]) - 3 * n([.77, .62, .16])), tuple(n([.77, .62, .16])))}
def disque(W, r, prof): a = np.arange(16) * np.pi / 8; P = np.array([(k * r * np.cos(t), k * r * np.sin(t), -prof, 1) for k in (0, .5, 1) for t in a]); return (P @ W.T)[:, :3]
for k, (o, v) in FEN.items():
    W = M.rep_sur(M.f_haut, o, v); c, ax = MV.axe_pene(MV.PENES[k]); an = MV.PENES[k]["angle"]; print(k, "fenetre", W[:3, 3].round(2), "Z", W[:3, 2].round(2), "cos axe/Z %.3f" % (ax @ W[:3, 2]))
    for prof in (.15, .25, .35):
        l = []
        for t in np.linspace(-an, an, 9): Q = F.applique(F.matrice(c, c + ax, t), disque(W, .36, prof)); l.append("%+.2f" % M.f_haut(Q, 1).max())
        print("   prof %.2f : f_haut max par angle (negatif = dans la garniture)" % prof, " ".join(l))
W = M.rep_sur(M.f_bas, (20.0, 5.0, -136.1), (1.0, 0, 0)); c = MV.INT; print("levier : fenetre", W[:3, 3].round(3), "Z", W[:3, 2].round(3), "rayon %.2f" % np.linalg.norm(W[1:3, 3] - c[1:]))
for prof in (.15, .25, .35, .45):
    l = []
    for t in np.linspace(-90, 90, 13): Q = F.applique(F.matrice(c, c + np.array([1.0, 0, 0]), t), disque(W, .55, prof)); l.append("%+.2f" % M.f_bas(Q, 1).max())
    print("   prof %.2f" % prof, " ".join(l))
