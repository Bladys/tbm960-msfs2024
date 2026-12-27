from pts25 import *
CV0, LV0 = Q.CV0, Q.LV0; k = (LV0[:-1] > 4) & (LV0[:-1] < 19); A = CV0[k]; g = np.polyfit(A[:, 1], A[:, 0], 1); print("droite u = %.4f a + %.3f ; ecart max %.3f" % (*g, np.abs(np.polyval(g, A[:, 1]) - A[:, 0]).max()))
n = np.array([1.0, -g[0]]); n /= np.linalg.norm(n); n = -n if n[0] > 0 else n           # dehors de la glace, vers le bas ?
W0 = T._dehors(CV0); print("w dir", W0[k][50], n)
for s in (0, .5, 1.0, 1.5, 2.0, 2.5, 3, 4): i = int(np.abs(LV0 - s).argmin()); print("s", s, CV0[i % len(CV0)].round(2), "H", Q.K.point(CV0[i % len(CV0)][None])[0].round(2))
for a in (-121.6, -121.2, -120.8, -120.4, -120.0, -119.6):
    q = np.array([np.polyval(g, a), a]); wd = W0[k][50]; r = []
    for w, d in ((-.30, -1.49), (-.12, -2.0), (.03, -2.6), (.30, -3.15)):
        P = Q.K.point((q + w * wd)[None], np.array([d]))[0]; R_ = REL(P[None])[:, 0]; sv = float(LV0[((CV0 - (R_[:2])) ** 2).sum(1).argmin()]); r.append("s_v %.2f w %.2f (paroi %.3f)" % (sv, R_[4], Q.paroi(R_[:, None])[0]))
    print(a, " | ".join(r))
