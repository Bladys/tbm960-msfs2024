"""Cale les images 1160,2 s (d2) et 1164,3 s (d4) de la video, cote droit du nez, sur les reperes connus ; puis mesure la tubulure et l'ecope droites."""
import json, sys
from joint_droit import *
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Rot
import cotes_fuselage as F
c = -1; A_S = PC.A_S
def sk(s, y): return PC.pt(s, PC.abscisse(s, y=y), c)
j = lambda y: float(PC.joint_fl(y, c))
PB = np.array(F.PARE_BRISE, float); i = np.argmin(np.abs(PB[:, 0]) + (PB[:, 1] > 18) * 50)
print("pare-brise", PB[np.argsort(-PB[:, 2])[:6]].round(2).tolist())
P0 = np.array([1.75, 19.55, -96.15])
H = dict(vis_haut=sk(PC.sj(3.97, c) - .74, 3.97), v1a=sk(j(-7.68) + .5, -7.68), v1b=sk(j(-7.68) - .5, -7.68), v2a=sk(j(-15.1) + .5, -15.1), v2b=sk(j(-15.1) - .5, -15.1), coin=sk(PC.sj(-5.76, c), -5.76), joint0=np.array([-10.15, 0.0, A_S - .25]), vg=P0 * [1, 1, 1], vd=P0 * [-1, 1, 1])
OBS = dict(
 d2=dict(vis_haut=(1849.4, 1313.9), v1a=(1847.8, 1632.6), v1b=(1863.5, 1634.9), v2a=(1899.7, 1825.3), v2b=(1916.2, 1830.7), coin=(1848.3, 1584.0), joint0=(2493.7, 1452.9)),
 d4=dict(vis_haut=(448.3, 1386.9), v1a=(444.2, 1721.9), v1b=(460.2, 1721.2), v2a=(504.2, 1942.3), v2b=(520.2, 1946.5), coin=(442.3, 1669.5)))
# coins bas interieurs des deux vitres : celui de gauche de l'image est la vitre droite (x < 0)
OBS["d2"]["vd"] = (1914.9, 1044.2); OBS["d2"]["vg"] = (1969.8, 1045.8); OBS["d4"]["vd"] = (638.1, 1104.3); OBS["d4"]["vg"] = (689.9, 1101.9)
CERCLE = dict(d2=[(2531.3, 1252.7), (2585.5, 1186.8), (2640.4, 1137.4), (2695.3, 1103.6), (2758.1, 1082.4), (2820.9, 1074.6), (2477.9, 1451.3), (2483.4, 1510.2), (2503, 1584.7), (2534.4, 1655.4), (2577.6, 1706.4)], d4=[])
COUT = dict(d2=[(1901, 1192), (1940.4, 1160.9), (1987.5, 1133.4)], d4=[])
def cam(q, X):
    f = np.exp(q[0]) * 1000; R = Rot.from_rotvec(q[1:4]).as_matrix(); V = (np.asarray(X, float) - q[4:7]) @ R.T; return np.stack([1920 + f * V[:, 0] / V[:, 2], 1080 + f * V[:, 1] / V[:, 2]], 1), V[:, 2]
t = np.linspace(0, 2 * np.pi, 721); CE = np.stack([10.1 * np.cos(t), 10.1 * np.sin(t), np.full(721, -3.85)], 1)
LT = np.array([PC.pt(float(PC.sl(l, c)), l, c) for l in np.linspace(2, 20, 90)])
def pres(P, Q):
    d = np.linalg.norm(P[:, None] - Q[None], axis=2); return d.min(1)
def res(q, im, tout=False):
    k = list(OBS[im]); p, z = cam(q, np.array([H[n] for n in k])); r = (p - np.array([OBS[im][n] for n in k])); w = np.array([.35 if n in ("vg", "vd") else 1.0 for n in k])
    if tout: return dict(zip(k, r.round(1).tolist()))
    o = [(r * w[:, None]).ravel()]
    if CERCLE[im]: o.append(pres(np.array(CERCLE[im]), cam(q, CE)[0]) * .7)
    if COUT[im]: o.append(pres(np.array(COUT[im]), cam(q, LT)[0]) * .7)
    return np.concatenate(o + [np.where(z < 5, 1000, 0)])
def depart(cible, pos):
    d = np.array(cible, float) - pos; d /= np.linalg.norm(d); x = np.cross(d, [0, 1, 0]); x /= np.linalg.norm(x); y = np.cross(d, x); return Rot.from_matrix(np.stack([x, y, d])).as_rotvec()
def cale(im, f=None):
    B = None
    for px in (-70, -110, -150):
        for pa in (30, 60, 100, 140):
            for lf in (1.0, 1.3) if f is None else (np.log(f / 1000),):
                pos = np.array([px, 10, pa], float); q0 = np.r_[lf, depart((-15, 0, -30) if im == "d2" else (-20, 0, -45), pos), pos]
                g = (lambda q: res(q, im)) if f is None else (lambda q: res(np.r_[np.log(f / 1000), q[1:]], im))
                try: s = least_squares(g, q0, loss="soft_l1", f_scale=3, x_scale=np.r_[.1, .1, .1, .1, 10, 10, 10], max_nfev=300)
                except Exception as e: continue
                if B is None or s.cost < B.cost: B = s
    q = B.x if f is None else np.r_[np.log(f / 1000), B.x[1:]]; return q, B.cost
if __name__ == "__main__":
    Q = {}
    for im in ("d2", "d4"):
        q, co = cale(im); Q[im] = q.tolist(); print(im, "f %.0f" % (np.exp(q[0]) * 1000), "pos", q[4:7].round(1), "cout %.1f" % co, res(q, im, True))
        if CERCLE[im]: print("  cercle", pres(np.array(CERCLE[im]), cam(q, CE)[0]).round(1), "joint", pres(np.array(COUT[im]), cam(q, LT)[0]).round(1))
    json.dump(Q, open("droit_cam.json", "w"))
