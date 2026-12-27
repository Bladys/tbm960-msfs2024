# points releves sur les photos calees (porte fermee) ramenes sur la garniture exacte : rayon de la camera jusqu'au champ
import sys, os
sys.dont_write_bytecode = True
SF = sys.argv[sys.argv.index("--") + 1]; sys.path[:0] = [SF, os.path.dirname(SF)]
import numpy as np, pieces_fus_porte_pilote as M
C = os.path.join("H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte_pilote/outils/cameras")
P = [("ar", "c980", 185.7, 190.7, M.f_haut), ("av", "c980", 528.0, 442.7, M.f_haut), ("haut", "c980", 457.0, 198.3, M.f_haut), ("levier", "c980", 330.0, 796.0, M.f_bas), ("av", "c330", 213.3, 281.0, M.f_haut), ("vis haut", "c980", 370.0, 174.0, M.f_haut)]
for n, c, x, y, f in P:
    z = np.load(os.path.join(C, c + ".npz")); R, o = z["R"], z["pos"]; d = np.array([(x - float(z["cx"])) / float(z["f"]), (y - float(z["cy"])) / float(z["f"]), 1.0]) @ R; d /= np.linalg.norm(d)
    t = np.arange(20, 170, .02); q = o + t[:, None] * d; ok = (q[:, 2] > -148.8) & (q[:, 2] < -113) & (q[:, 0] > 14.2) & (q[:, 0] < 27) & (q[:, 1] > -14) & (q[:, 1] < 30); g = np.full(len(t), 9.0); g[ok] = f(q[ok], 1); k = np.nonzero(g <= 0)[0]
    if not len(k): print(n, c, "ne touche pas"); continue
    p = q[k[0]]; G = np.array([f((p + v)[None], 1)[0] - f((p - v)[None], 1)[0] for v in np.eye(3) * .05]); G /= np.linalg.norm(G); r = M.REL(p[None])[:, 0]
    print("%-9s %s  point %s  normale %s  prof %.2f  e %.2f  echelle %.1f px/in, face a la camera %.2f" % (n, c, np.round(p, 2), np.round(G, 2), r[2], r[3], float(z["f"]) / float((p - o) @ R[2]), -float(G @ d)))
R = M.trous_()
for m, n in zip(R["voyants"] + [R["voyant_levier"]], ("ar", "av", "haut", "levier")): print("actuel %-7s %s normale %s" % (n, np.round(m[:3, 3], 2), np.round(m[:3, 2], 2)))
