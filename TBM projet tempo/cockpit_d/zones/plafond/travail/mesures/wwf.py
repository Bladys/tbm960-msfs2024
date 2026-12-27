import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/plafond/travail/mesures")
from wwd import *
p0 = np.load("H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/plafond/travail/mesures/wwd_2000.npy")
f1 = lambda q, F: np.r_[(cam(np.r_[q[:6], F, q[6:]], np.c_[X[:, :2], X[:, 2] * (q[8] / HT)]) - Z).ravel(), (q[8] - HT) / .5]
v = np.r_[p0[:6], p0[7:9], HT]; Fp = p0[6]
for F in (1200, 1500, 2000, 2600, 3300, 4200, 5500):
    v = v.copy(); o = np.array([-20, 40, 0]); v[:3] = o + (v[:3] - o) * F / Fp; Fp = F
    s = least_squares(f1, v, args=(F,), loss="soft_l1", f_scale=2, max_nfev=400, x_scale=np.r_[50, 50, 50, .1, .1, .1, 200, 200, 1]); v = s.x; r = f1(v, F)[:2 * len(X)]; print("f %d cout %.1f ecart type %.1f centre %.0f %.0f tete %.1f" % (F, s.cost, r.std(), v[6], v[7], v[8]), "camera", v[:3].round(0), flush=True); np.save("H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/plafond/travail/mesures/wwf_%d.npy" % F, np.r_[v[:6], F, v[6:]])
