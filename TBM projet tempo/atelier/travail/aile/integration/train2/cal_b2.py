# photo b : camera recalee sur la jambe et la roue SEULES (aucun point des portes), focale balayee ; puis mesure des deux portes
import rast as R, ch, sys, numpy as np, mouvement as K, cotes_aile as G
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Ro
R.charge(ch.U + "ens0.npz"); c0 = R.camb(); S0 = .64
T, N, M, O, MM = R.pose(dict(amorti=S0)); noms = [str(n) for n in R.CL.Z["noms"]]; gr = [str(g) for g in R.CL.Z["groupes"]]; gro = np.array([gr[R.CL.Z["G"][np.nonzero(R.CL.Z["O"] == i)[0][0]]] for i in range(len(noms))])
CR = {n: np.load(ch.U + "ref/r1_%s.npz" % n) for n in ("haut", "mil", "roue")}
def pt(vue, u, v):
    """point du modele (repere H, etat de repos) sous le pixel (u, v) du recadrage agrandi ; rend aussi l'objet et son groupe"""
    q = CR[vue]; b, k = q["b"], q["k"]; z = float(q["prof"][int(v), int(u)]); i = int(q["ident"][int(v), int(u)]); uv = (b[0] + u / k, b[1] + v / k); o, d = R.rayon(c0, uv); X = o + d * z; g = gro[i]; m = MM[g] if g in MM else np.eye(4); return np.linalg.inv(m)[:3] @ np.r_[X, 1], noms[i], g, uv
P = lambda b, k: (lambda u, v: (b[0] + u / k, b[1] + v / k)); h, m, r = P((790, 130), 5), P((790, 340), 5), P((720, 540), 3)
# nom : (recadrage, px modele, px photo (image entiere), poids)
L = {"axe_h": ("mil", 268, 100, m(258, 110), 1), "axe_h_haut": ("mil", 292, 34, m(281, 56), .6), "axe_h_bas": ("mil", 294, 164, m(281, 166), .6), "vis_fut": ("haut", 460, 903, h(468, 902), 1), "graisseur_h": ("haut", 527, 1149, h(526, 1153), 1), "oblong_h": ("haut", 700, 1329, h(700, 1333), 1),
     "sommet_int": ("mil", 657, 523, m(664, 512), 1), "sommet_nez": ("mil", 917, 507, m(916, 497), 1), "axe_b": ("mil", 262, 836, m(262, 818), 1), "vis_or": ("mil", 828, 787, m(829, 780), 1), "collier": ("mil", 898, 795, m(900, 788), 1),
     "moyeu": ("roue", 250, 662, r(232, 665), .7), "bouchon": ("mil", 440, 940, m(445, 940), .5), "vis_roue_h": ("roue", 293, 454, r(279, 456), .7), "vis_roue_b": ("roue", 275, 791, r(264, 793), .7)}
Q = {k: pt(*v[:3]) for k, v in L.items()}
for k, v in Q.items(): print("%-12s" % k, v[1], v[2], np.round(v[0], 2), "px modele", np.round(v[3], 1), "photo", np.round(L[k][3], 1))
KN = list(L); X0 = np.array([Q[k][0] for k in KN]); GG = [Q[k][2] for k in KN]; Y = np.array([L[k][3] for k in KN], float); W = np.array([L[k][4] for k in KN])
def place(s, X=X0, G_=GG):
    MM = K.etat(amorti=float(s)); return np.array([MM[g][:3, :3] @ x + MM[g][:3, 3] for x, g in zip(X, G_)])
OO = np.array([76.26, -36.0, -160.0]); Z0 = float((c0["M"] @ (OO - c0["C"]))[2])
def cam(p, f):
    R_ = Ro.from_rotvec(p[:3]).as_matrix() @ c0["M"]; q = c0["M"] @ (OO - c0["C"]); t = q * np.array([1, 1, 0]) + np.array([p[3], p[4], Z0 * f / c0["f"] * np.exp(p[5])]); t[:2] = t[:2]; return dict(M=R_, C=OO - np.linalg.solve(R_, t), f=f, pp=c0["pp"])
def res(p, f): c = cam(p, f); u, z = R.proj(c, place(p[6])); return ((u - Y) * W[:, None] / 2.5).ravel()
def fit(f):
    s = least_squares(lambda p: np.r_[res(p, f), (p[6] - .64) / .05], np.r_[np.zeros(6), .64], loss="soft_l1", f_scale=1.5, x_scale=[.02, .02, .02, .5, .5, .02, .05]); return s
if __name__ == "__main__":
    for f in (1800, 2100, 2400, 2700, 3000, 3500, 4200, 5500):
        s = fit(f); r_ = res(s.x, f).reshape(-1, 2) * 2.5 / W[:, None]; print("f %d cout %.2f amorti %.3f ecart moyen %.1f px" % (f, s.cost, s.x[6], np.linalg.norm(r_, axis=1).mean()), " ".join("%s(%.0f,%.0f)" % (k[:9], *e) for k, e in zip(KN, r_)))
