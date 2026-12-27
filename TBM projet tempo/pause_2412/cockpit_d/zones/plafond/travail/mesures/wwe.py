import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/plafond/travail/mesures")
from wwd import *
from scipy.spatial.transform import Rotation as Ro
def essai(f0, sig, h=None):
    best = None
    for cap in (-80, -65, -50, -35):
        for site in (15, 35, 55):
            for ro in (-60, -35, -10, 15, 40, 65):
                c, s_ = math.radians(cap), math.radians(site); D = np.array([math.sin(c) * math.cos(s_), math.sin(s_), math.cos(c) * math.cos(s_)]); 
                for sg in (1, -1):
                    D1 = D * np.array([sg, 1, 1]); C = np.array([0, 40, 0]) + D1 * f0 / 3.2; z = -D1; x = np.cross(-np.array([0, 1, 0]), z); x /= np.linalg.norm(x); y = np.cross(z, x); M = np.stack([x, y, z]); r = math.radians(ro); M = np.array([[math.cos(r), -math.sin(r), 0], [math.sin(r), math.cos(r), 0], [0, 0, 1]]) @ M; q0 = np.r_[C, Ro.from_matrix(M).as_rotvec(), f0, 900, 683]; q = cam(q0, X); 
                    e = q - Z; e = np.sqrt(((e - e.mean(0)) ** 2).sum(1).mean())
                    if best is None or e < best[0]: best = (e, q0)
    f = lambda q: np.r_[(cam(q, np.c_[X[:, :2], X[:, 2] * ((q[9] if h is None else h) / HT)]) - Z).ravel(), (q[7] - 900) / 300, (q[8] - 683) / 300, (q[9] - HT) / 1.0, np.log(max(q[6], 1) / f0) / sig]
    s = least_squares(f, np.r_[best[1], HT], loss="soft_l1", f_scale=2, max_nfev=400, x_scale=np.r_[50, 50, 50, .1, .1, .1, 500, 200, 200, 1]); return s, f, best[0]
if __name__ == "__main__":
    for f0 in (2000, 3500, 5000):
        s, f, e0 = essai(f0, .3); p = s.x; r = f(p)[:2 * len(X)].reshape(-1, 2); print("f0 %d (depart %.0f px) cout %.1f ecart type %.1f px f %.0f centre %.0f %.0f tete %.1f" % (f0, e0, s.cost, r.std(), p[6], p[7], p[8], p[9]), "camera", p[:3].round(0), flush=True); np.save("H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/plafond/travail/mesures/wwd_%d.npy" % f0, p)
    print(np.round(r, 1).tolist())
