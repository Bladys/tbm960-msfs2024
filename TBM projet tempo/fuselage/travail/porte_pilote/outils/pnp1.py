from lev3 import *
import camhls as H
from scipy.optimize import least_squares
b2h = lambda q: np.stack([np.asarray(q, float)[..., 0] / 2.5, 520 + np.asarray(q, float)[..., 1] / 2.5], -1); h2b = lambda q: np.stack([q[..., 0] * 2.5, (q[..., 1] - 520) * 2.5], -1)
P0 = list(H.PC); print("cam cabine", np.round(P0, 3))
def proj(p, X): H.PC = list(p) + P0[7:]; r = h2b(H.phls(X)); H.PC = P0; return r
def rayon(p, px): H.PC = list(p) + P0[7:]; r = H.rhls(b2h(np.array(px, float))); H.PC = P0; return r
def cer(c, r, n, k=72):
    n = np.array(n, float); n /= np.linalg.norm(n); u = np.cross([0, 1.0, 0], n); u /= np.linalg.norm(u); v = np.cross(n, u); t = np.linspace(0, 2 * np.pi, k + 1); return np.array(c) + r * (np.cos(t)[:, None] * u + np.sin(t)[:, None] * v)
def face(a, y):
    x = np.arange(18, 26.5, .02); P = np.stack([x, np.full(len(x), y), np.full(len(x), a)], 1); r = REL(P); g = r[2] - r[10]; i = np.nonzero((g[:-1] < 0) & (g[1:] >= 0))[0]; return P[i[0]] if len(i) else None
LIM = np.array([p for p in (face(a, float(lim_face(a))) for a in np.arange(-141, -116.5, .5)) if p is not None])
k, C = F.contour("vitre_pilote", -.2); GL = k.point(C, -.45); GL = GL[(GL[:, 1] < 14)]; GL = GL[np.argsort(GL[:, 2])]
C9 = [(340, 878), (400, 838), (440, 800), (480, 765), (500, 757), (520, 760), (535, 766), (550, 772), (575, 773), (590, 763), (600, 755)]
COU = np.array([surx(r980, p, lambda a: np.full(np.shape(a), 20.75)) for p in C9]); COU = COU[np.argsort(COU[:, 2])]
BT, VT = cer((23.58, 6.05, -124.45), .565, (-1, 0, 0)), cer(tuple(NEZ_P), 1.05, NEZ_N)
c_ = [("limite", LIM, [(370, 690), (450, 665), (500, 650), (600, 622), (780, 565), (850, 548), (900, 530), (950, 515), (1000, 500), (1050, 483), (1100, 468), (1200, 460), (1240, 455)], .7),
      ("glace", GL, [(400, 457), (500, 440), (600, 428), (700, 410), (800, 396), (850, 388)], .7),
      ("couture", COU, [(710, 1000), (750, 960), (800, 920), (850, 886), (900, 862), (950, 845), (1000, 833), (1050, 825), (1100, 810), (1150, 782), (1200, 742)], .7),
      ("bouton", BT, [(873, 652), (855, 717), (847, 695), (882, 665)], 1.5), ("bouche", VT, [(1092, 583), (1240, 575), (1170, 529), (1155, 637)], 1.5)]
def dl(Q, q):
    a, b = Q[:-1], Q[1:]; ab = b - a; t = np.clip(((q[:, None] - a) * ab).sum(2) / np.maximum((ab ** 2).sum(1), 1e-9), 0, 1); v = q[:, None] - (a + t[..., None] * ab); n = np.linalg.norm(v, axis=2); i = n.argmin(1); return v[np.arange(len(q)), i]
def res(p, det=False):
    R = []; D = {}
    for nom, X, q, w in c_: v = dl(proj(p, X), np.array(q, float)); D[nom] = np.linalg.norm(v, axis=1); R.append((v * w).ravel())
    for X, q in ((BT[:-1].mean(0), (865, 684)), (VT[:-1].mean(0), (1166, 583))): v = proj(p, X[None])[0] - q; R.append(v); D["c%d" % q[0]] = v
    return (np.concatenate(R), D) if det else np.concatenate(R)
if __name__ == "__main__":
    p0 = np.array(P0[:7]); r, D = res(p0, True); print("avant", {k: np.round(v, 0).tolist() for k, v in D.items()})
    ech = np.array([2, 2, 2, .03, .03, .03, 60.0]); pr = lambda q: np.r_[res(p0 + q * ech), .8 * q]
    s = least_squares(pr, np.zeros(7), loss="soft_l1", f_scale=6); p = p0 + s.x * ech; r, D = res(p, True); print("cam", np.round(p, 3), "ecart/ech", np.round(s.x, 2)); print("apres", {k: np.round(v, 0).tolist() for k, v in D.items()}); np.save("hls3.npy", p)
    for n, X in (("rosace", (23.3, 5.97, -132.40)), ("bout avant levier", (22.6, 6.6, -127.0)), ("bouche", tuple(NEZ_P)), ("bouton", (23.58, 6.05, -124.45))): print(n, proj(p, np.array([X]))[0].round(0))
