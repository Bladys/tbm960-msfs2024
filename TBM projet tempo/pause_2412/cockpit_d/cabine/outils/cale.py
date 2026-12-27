# Cale les trois photos de F-HAHF (EB237652, 653, 654) sur les hublots du modele, dans le repere H (pouces).
# Inconnues : une camera par photo (position, rotation, focale, k1) ; communes : retrait d du contour visible, enfoncement t vers l'interieur.
import json, sys, numpy as np
from scipy.optimize import least_squares
from scipy.spatial import ConvexHull
from scipy.spatial.transform import Rotation as R
T = "H:/TBM 980/TBM 960/TBM projet tempo/"; W = T + "cockpit_d/cabine/travail/"
Z = np.load(T + "cockpit/recherche/cotes/interieur.npz")
S0 = np.diag([-1., -1., 1.])                      # regarde vers le nez : droite de l'image = -x, bas = -y, profondeur = +a
def rot(c): return R.from_rotvec(c[3:6]).as_matrix() @ S0
def proj(c, P):
    Q = (np.atleast_2d(P) - c[:3]) @ rot(c).T; z = np.maximum(Q[:, 2], 1e-3); X, Y = Q[:, 0] / z, Q[:, 1] / z; r2 = X * X + Y * Y; g = 1 + c[9] * r2 + c[10] * r2 * r2
    return np.stack([c[7] + c[6] * X * g, c[8] + c[6] * Y * g], 1), Q[:, 2]
def rayon(c, uv):
    uv = np.atleast_2d(np.asarray(uv, float)); X = (uv[:, 0] - c[7]) / c[6]; Y = (uv[:, 1] - c[8]) / c[6]; x, y = X.copy(), Y.copy()
    for _ in range(30): r2 = x * x + y * y; g = 1 + c[9] * r2 + c[10] * r2 * r2; x, y = X / g, Y / g
    d = np.stack([x, y, np.ones(len(x))], 1) @ rot(c); return d / np.linalg.norm(d, axis=1)[:, None]
def contour(n):
    v = Z["VITRE_HUBLOT_" + n + "|v"].astype(float); h = v[ConvexHull(v[:, 1:]).vertices]
    # points tous les ~1 in le long du contour
    P = [];
    for i in range(len(h)):
        a, b = h[i], h[(i + 1) % len(h)]; m = max(1, int(np.linalg.norm(b - a) / 1.)); P += [a + (b - a) * j / m for j in range(m)]
    return np.array(P)
C3 = {n: contour(n) for n in ("F1", "F2", "F3", "R1", "R2", "R3", "R4")}
def deforme(n, d, t):
    """contour ramene de d vers le centre et enfonce de t vers l'axe de l'avion"""
    P = C3[n]; c = P.mean(0); u = P - c; L = np.linalg.norm(u[:, 1:], axis=1)[:, None]; Q = c + u * (1 - d / L); Q[:, 0] -= np.sign(c[0]) * t; return Q
B = json.load(open(W + "bleu.json"))
OBS = {"EB237652": {"R1": 8, "R2": 5, "R3": 4, "R4": 1}, "EB237653": {"F2": 0, "F1": 3, "R1": 2, "R2": 1}, "EB237654": {"R2": 0, "R1": 2}}
TAILLE = {"EB237652": (6720, 4480), "EB237653": (4480, 6720), "EB237654": (4480, 6720)}
FOC = {"EB237652": 2240., "EB237653": 3360., "EB237654": 4480.}
C0 = {"EB237652": [20., 14., -238., 0., 1.05, 0.], "EB237653": [-1.5, 8.8, -218., 0., .03, 0.], "EB237654": [10., 14., -222., .1, .55, 0.]}
def segments(h): return h, np.roll(h, -1, 0)
def dist(P, h):
    """distance signee min d'un point aux segments de l'enveloppe"""
    A, Bb = segments(h); d = Bb - A; L2 = (d ** 2).sum(1); q = P[:, None] - A[None]; s = np.clip((q * d).sum(2) / L2, 0, 1); e = q - s[..., None] * d; return np.sqrt((e ** 2).sum(2)).min(1)
IM = list(OBS)
def depaq(p): return {n: np.r_[p[2 + 8 * i:2 + 8 * i + 6], p[2 + 8 * i + 6], TAILLE[n][0] / 2, TAILLE[n][1] / 2, p[2 + 8 * i + 7], 0.] for i, n in enumerate(IM)}
def res(p, det=False):
    d, t = p[0], p[1]; cam = depaq(p); r = []; D = {}
    for n in IM:
        W_, H_ = TAILLE[n]
        for w, k in OBS[n].items():
            h = np.array(B[n][k]["hull"]); uv, z = proj(cam[n], deforme(w, d, t)); e = dist(uv, h)
            bord = (uv[:, 0] < 30) | (uv[:, 0] > W_ - 30)
            if n == "EB237654" and w == "R1": bord |= uv[:, 1] > 1800          # cache par l'appui-tete
            if n == "EB237652" and w == "R2": bord |= uv[:, 0] < 2600          # flamme rouge
            e = np.where(bord, 0, e); r.append(e / (6. * FOC[n] / 2240)); D[n + " " + w] = round(float(np.sqrt((e[~bord] ** 2).mean())), 1)
        c = cam[n]; r.append([(c[6] / FOC[n] - 1) / .015, c[9] / .02])
    r.append([(d - .2) / .5, (t - .8) / .8]); 
    if det: return D
    r = np.concatenate(r); return np.arctan(r / 4) * 4
if __name__ == "__main__":
    p = np.r_[.2, .8, np.concatenate([np.r_[C0[n], FOC[n], 0.] for n in IM])]; xs = np.r_[.2, .5, np.tile([2, 2, 2, .02, .02, .02, 30, .01], 3)]
    # premiere passe : chaque photo seule sans arctan fort
    best = None
    for y0 in (.8, 1.05, 1.3):
        for y4 in (.35, .55, .8):
            q = p.copy(); q[2 + 4] = y0; q[2 + 16 + 4] = y4
            s = least_squares(res, q, x_scale=xs, max_nfev=150)
            if best is None or s.cost < best.cost: best = s
    s = least_squares(res, best.x, x_scale=xs, max_nfev=400); p = s.x
    J = s.jac; cov = np.linalg.pinv(J.T @ J); sd = np.sqrt(np.diag(cov))
    print("cout %.1f  retrait %.2f in  enfoncement %.2f in" % (s.cost, p[0], p[1])); cam = depaq(p)
    for i, n in enumerate(IM): print(n, "C", cam[n][:3].round(2), "w", cam[n][3:6].round(3), "f", cam[n][6].round(0), "k1", cam[n][9].round(4), " +/- C", sd[2 + 8 * i:5 + 8 * i].round(2))
    print(res(p, True)); json.dump({n: cam[n].tolist() for n in IM} | {"d": p[0], "t": p[1]}, open(W + "cameras.json", "w"), indent=0)
