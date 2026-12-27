import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/plafond/travail/mesures")
from cam07ab import *
p0 = np.load("H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/plafond/travail/mesures/cam07ab.npy")
for f in (3500, 2500, 1800, 1300, 7000):
    g = p0.copy()
    for i in (0, 7):                                     # recule la camera avec la focale
        c = g[i:i + 7]; o = PL.p(40, 40); g[i:i + 3] = o + (c[:3] - o) * f / c[6]; g[i + 6] = f
    fx = lambda v: np.r_[v[:6], f, v[6:12], f, v[12:]]; ix = [i for i in range(33) if i not in (6, 13)]
    s = least_squares(lambda v: res2(fx(v)), g[ix], loss="soft_l1", f_scale=1.5, max_nfev=80, x_scale=np.r_[np.tile([1, 1, 1, .1, .1, .1], 2), np.ones(19)]); ca, cb, h, dn, il, U, V = unpack(fx(s.x)); print("f %d cout %.1f tete %.2f nom %.2f" % (f, s.cost, h, dn), "U", U.round(1), "V", V.round(1), "camera", np.round(PL.uv(cb[:3]), 0), flush=True)
    np.save("H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/plafond/travail/mesures/cam07_f%d.npy" % f, fx(s.x))
