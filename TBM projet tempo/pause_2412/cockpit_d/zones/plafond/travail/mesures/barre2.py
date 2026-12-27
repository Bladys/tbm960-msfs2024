# -*- coding: utf-8 -*-
import sys, time, numpy as np
sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/plafond/travail/mesures")
from barre import *
F0 = {"2643": .859 / .3575, "2376": .859 / .44}
def cale(d, f0, tours=((-6, 14), (2, 14), (10, 14), (-6, 22), (2, 22), (10, 22)), haut=(-6, 0, 5), sig=.05):
    best = None
    for dx, dist in tours:
        for dy in haut:
            P0 = H(0, 30.0) + B.n * dist + np.array([dx, 0, 0]) - B.v * dy; z = H(-15, 30.0) - P0; z = z / np.linalg.norm(z); x = np.array([-1.0, 0, 0]); x = x - (x @ z) * z; x /= np.linalg.norm(x); y = np.cross(z, x); M = np.stack([x, y, z]); th = np.arccos(np.clip((np.trace(M) - 1) / 2, -1, 1)); ax = np.array([M[2, 1] - M[1, 2], M[0, 2] - M[2, 0], M[1, 0] - M[0, 1]]) / (2 * np.sin(th) + 1e-12)
            g = lambda c: np.r_[residus(c, d), (c[6] - f0) / (sig * f0) * 3]
            s = least_squares(g, np.r_[P0, ax * th, f0], loss="soft_l1", f_scale=3.0, x_scale=np.r_[1, 1, 1, .1, .1, .1, .3], max_nfev=200)
            if best is None or s.cost < best.cost: best = s
    return best
if __name__ == "__main__":
    out = []
    for nom, d in V.items():
        s = cale(d, F0[nom]); r = residus(s.x, d); print(nom, "cout %.1f" % s.cost, "camera", np.round(s.x, 3), "uv", np.round(B.uv(s.x[:3]), 0), flush=True); n = [str(q) for q, _ in d["pts"] for _ in (0, 1)] + [str(q[:2]) for q in d["lig"]]
        print("   ", " ; ".join("%s %.1f" % (a, b) for a, b in zip(n, r))); out.append(s.x)
    np.save("H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/plafond/travail/mesures/barre_cam.npy", np.stack(out))
