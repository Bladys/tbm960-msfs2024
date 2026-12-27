# mesures et sauvegarde des mailles de pieces6_porte : $PY mes.py [noms...]
import sys, time, pickle, os, traceback; T = "H:/TBM 980/TBM 960/TBM projet tempo/"; W = T + "refonte/porte6/src/"; sys.path[:0] = [W + "travail_porte/corr/neuf", W]; sys.dont_write_bytecode = True
import numpy as np, peau as K, pieces6_porte as M
F = W + "travail_porte/corr/mailles.pkl"; D = pickle.load(open(F, "rb")) if os.path.exists(F) else {}
class Tous(set):
    pass
noms = sys.argv[1:] or ["PP_GARNITURE_HAUT", "PP_GARNITURE_BAS", "PP_ACCOUDOIR", "PP_JOINT_GLACE", "PP_PLACARD", "PP_LISERE", "PP6_JOINT_PORTE", "PP6_MONTANT_G", "PP6_PAROI_BASSE_G", "PP6_PARE_BRISE_G", "PP6_JOINTS_G", "PP6_MONTANT_D", "PP6_PAROI_BASSE_D", "PP6_PARE_BRISE_D", "PP6_JOINTS_D", "PP6_JOINT_GLACE_D", "PP6_ACCOUDOIR_D"]
for n in noms:
    t = time.time()
    try:
        m, d = M.mailles({n})[n]; D[n] = (m.V, m.N, m.F, m.UV, m.T.astype(str)); tr = m.triangles(); g = np.cross(m.V[tr[:, 1]] - m.V[tr[:, 0]], m.V[tr[:, 2]] - m.V[tr[:, 0]]); a = np.linalg.norm(g, axis=1); c = (g[:, None] / np.maximum(a, 1e-15)[:, None, None] * m.N[tr]).sum(2); de = K.densite(m)
        print("%-22s %6d tri  retournes %d  nuls %d  angle face/normale max %.0f  uv %.3f-%.3f (2/98 %%)  %.1f s" % (n, m.nb, int(((c < 0).all(1) & (a > 1e-9)).sum()), int((a < 1e-8).sum()), np.degrees(np.arccos(np.clip(c[a > 1e-6].min(), -1, 1))), de[2], de[3], time.time() - t), flush=True)
    except Exception as x: print(n, "ECHEC", repr(x)[:300]); traceback.print_exc(limit=-3)
pickle.dump(D, open(F, "wb"))
