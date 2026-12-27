from pnp1 import *
LIM = np.array([p for p in (face(a, float(lim_face(a))) for a in np.arange(-141, -113.6, .5)) if p is not None])
k, C = F.contour("vitre_pilote", -.2); C = T.serre(C, .2, .2); GA = k.point(C, -.45)
i = np.argsort(GA[:, 2]); bas = []
for a in np.arange(GA[:, 2].min() + 2.5, GA[:, 2].max() - 1.5, .5):
    c = GA[np.abs(GA[:, 2] - a) < .3]; bas.append(c[c[:, 1].argmin()])
GL = np.array(bas); print("glace bas", GL[::8].round(2).tolist())
c_ = [("limite", LIM, [(370, 690), (450, 665), (500, 650), (600, 622), (780, 565), (850, 548), (900, 530), (950, 515), (1000, 500), (1050, 483), (1100, 468), (1200, 460), (1240, 455)], .7),
      ("glace", GL, [(400, 457), (500, 440), (600, 428), (700, 410), (800, 396), (850, 388)], .7),
      ("couture", COU, [(710, 1000), (750, 960), (800, 920), (850, 886), (900, 862), (950, 845), (1000, 833), (1050, 825), (1100, 810), (1150, 782), (1200, 742)], .7),
      ("bouton", BT, [(873, 652), (855, 717), (847, 695), (882, 665)], 1.5), ("bouche", VT, [(1092, 583), (1240, 575), (1170, 529), (1155, 637)], 1.5)]
def corr(q, u): x, y = (q[..., 0] - 850) / 400, (q[..., 1] - 700) / 400; B = np.stack([np.ones_like(x), x, y, x * x, x * y, y * y], -1); return q + B @ u.reshape(6, 2)
base = lambda X: proj(P0[:7], X)
def res2(u, det=False):
    R = []; D = {}
    for nom, X, q, w in c_: v = dl(corr(base(X), u), np.array(q, float)); D[nom] = np.linalg.norm(v, axis=1); R.append((v * w).ravel())
    for X, q in ((BT[:-1].mean(0), (865, 684)), (VT[:-1].mean(0), (1166, 583))): v = corr(base(X[None]), u)[0] - q; R.append(v); D["c%d" % q[0]] = v
    return (np.concatenate(R), D) if det else np.concatenate(R)
_u = None
def ajuste(ordre=1, reg=.05):
    m = np.zeros(12, bool); m[:6 if ordre == 1 else 12] = True
    def f(z): u = np.zeros(12); u[m] = z; return np.r_[res2(u), reg * z, .25 * u[6:]]
    s = least_squares(f, np.zeros(m.sum()), loss="soft_l1", f_scale=6); u = np.zeros(12); u[m] = s.x; return u
if __name__ == "__main__":
    for o in (1, 2):
        u = ajuste(o); r, D = res2(u, True); print("ordre", o, u.reshape(6, 2).round(1).tolist()); print("   ", {k: np.round(v, 0).tolist() for k, v in D.items()})
        for n, X in (("rosace fig", (23.3, 5.97, -132.40)), ("rosace x24", (24.0, 5.97, -132.40)), ("bouton", (23.58, 6.05, -124.45))): print("   ", n, corr(base(np.array([X])), u)[0].round(0))
        np.save("hls_corr%d.npy" % o, u)
