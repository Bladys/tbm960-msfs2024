"""Relevement d'une photo supplementaire sur les points deja connus (faisceau.npz) : ajoute la camera a cameras_plus.json.
Points en pixels de la photo entiere, releves sur les loupes."""
import json, os, sys, numpy as np
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Rot
from faisceau import base, TAILLE, LARG, PLAN
Z = np.load("faisceau.npz", allow_pickle=True); PT = {str(n): Z["X"][i] for i, n in enumerate(Z["noms"])}
def z(im, x0, y0, k, P): return {n: (x0 + p[0] / k, y0 + p[1] / k) for n, p in P.items()}
R = {}
R["fhahf651"] = dict(
 F1_HAV_G=(1808.5, 964.5), F1_HAR_G=(1891.2, 966.4), F1_BAV_G=(1812.4, 1064.9), F1_BAR_G=(1897.1, 1068.2),
 F2_HAV_G=(1991.4, 973.8), F2_HAR_G=(2069.6, 976.6), F2_BAV_G=(1997.1, 1071.9), F2_BAR_G=(2078.8, 1075.5),
 BAG_HAV_G=(1180.1, 1111.5), BAG_HAR_G=(1311.1, 1115.6), J2xB_G=(1158.0, 1238.0), J1xB_G=(824.6, 1229.8), PD_BEND_G=(1748.5, 1081.4),
 RT_AR=(3341.5, 495.0), RT_AV=(3199.5, 483.5), FT_AV=(3166.5, 487.2), DG_HAV=(3126.2, 531.2), DG_BAR=(2842.9, 880.8), RH_AV=(3170.6, 538.6), RH_AR=(3262.1, 545.6), FR_AV_G=(2769.2, 968.5), TAB=(3190.0, 807.1), TE_TAB=(3219.6, 807.1))
R["n960dh"] = dict(
 F1_HAV_G=(1969.5, 1105.6), F1_HAR_G=(2044.0, 1110.5), F1_BAV_G=(1977.1, 1209.0), F1_BAR_G=(2054.6, 1211.8), F2_HAV_G=(2142.1, 1121.8), F2_HAR_G=(2212.1, 1126.1), F2_BAV_G=(2147.2, 1220.3), F2_BAR_G=(2221.9, 1224.1),
 BAG_HAV_G=(1353.9, 1243.8), BAG_HAR_G=(1486.6, 1248.5), J2xB_G=(1327.5, 1376.2), J1xB_G=(978.7, 1361.3), PD_BEND_G=(1915.8, 1224.2),
 FT_AV=(3099.0, 707.0), RT_AV=(3122.0, 707.7), RT_AR=(3227.3, 727.4), RH_AV=(3103.0, 756.4), RH_AR=(3167.8, 768.6), DG_HAV=(3063.5, 746.2), DG_BAR=(2848.7, 1058.0), FR_AV_G=(2789.5, 1138.6), FR_AR=(2989.5, 1168.9), TAB=(3118.4, 1002.8), TE_TAB=(3144.1, 1006.4))
INIT = dict(n960dh=((420, 0, 60), (0, 0, -160), 3400), fhahf651=((560, 20, 40), (0, 0, -150), 3400))
SIGMA = dict(F1=(1.2), F2=(1.2))
def cale(ph):
    N = list(R[ph]); U = np.array([R[ph][n] for n in N]); X = np.array([PT[n] if n in PT else PT[n[:-2]] for n in N]); W = TAILLE[ph]; pos, cible, f = INIT[ph]
    for i, n in enumerate(N):
        if n in PLAN: X[i, 0] = np.sign(pos[0]) * LARG.get(n, 0)
    v0 = np.r_[np.log(f / 1000), Rot.from_matrix(base(np.array(pos, float), cible)).as_rotvec(), pos, 0]
    def pr(v, X):
        Xc = Rot.from_rotvec(v[1:4]).as_matrix() @ (X - v[4:7]).T; u = Xc[:2] / Xc[2]; r2 = (u ** 2).sum(0); u = u * (1 + v[7] * r2); g = np.exp(v[0]) * 1000; return np.stack([W[0] / 2 + g * u[0], W[1] / 2 + g * u[1]], 1)
    g = lambda v: np.r_[((pr(v, X) - U) / 1.5).ravel(), v[7] / .1]
    r = least_squares(g, v0, loss="soft_l1", f_scale=3, x_scale=[.05, .02, .02, .02, 8, 8, 8, .05], max_nfev=3000); r = least_squares(g, r.x, loss="soft_l1", f_scale=1.5, x_scale=[.05, .02, .02, .02, 8, 8, 8, .05], max_nfev=3000); e = pr(r.x, X) - U
    print("%s f=%.0f k1=%.3f position %s eqm %.2f px" % (ph, np.exp(r.x[0]) * 1000, r.x[7], np.round(r.x[4:7], 1), np.sqrt((e ** 2).mean())))
    print("   " + "  ".join("%s(%.1f,%.1f)" % (n, *d) for n, d in zip(N, e))); return r.x
if __name__ == "__main__":
    J = json.load(open("cameras_plus.json")) if os.path.exists("cameras_plus.json") else {}
    for ph in (sys.argv[1:] or list(R)): J[ph] = list(map(float, cale(ph)))
    json.dump(J, open("cameras_plus.json", "w"), indent=1)
