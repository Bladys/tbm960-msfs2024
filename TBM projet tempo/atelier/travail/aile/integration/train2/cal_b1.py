# calage de la photo b (Daher « trappe basse b ») : jante + pneu, cout selon la focale (reprise de camera_b.py sans rien ecrire)
import ch, sys, numpy as np
sys.path.insert(0, ch.R + "train_jambe/outils")
import camera_b as cb
from scipy.optimize import least_squares
for f in (1700, 1900, 2100, 2300, 2500, 2700, 3000, 3500, 4200, 5500):
    for n, c in cb.pose(f):
        if n[2] < 0 or n[0] < 0: continue
        cc = cb.RR * c
        def res(q):
            zr, W, nn, rm, D0 = q; O = cc - zr * n; po = [p for p in cb.silh(f, n, O, W, nn, rm, D0) if len(p) > 3]
            if not po: return np.full(len(cb.tire) + 2, 99.)
            return np.r_[np.min([cb.dist(cb.tire, p) for p in po], axis=0), (W - 5.55) / .1, (D0 - 17.6) / .15]
        best = None
        for rm0 in (5.2, 6.0, 6.8):
            s = least_squares(res, [-2.3, 5.55, 2.6, rm0, 17.6], bounds=([-4, 4.5, 1.8, 3.5, 16.5], [0, 6.5, 5, 8, 18.5]), loss="soft_l1", x_scale=[.3, .2, .4, .4, .2], max_nfev=200)
            if best is None or s.cost < best.cost: best = s
        r = res(best.x)[:-2]; print(f, "n", n, "cout %.2f rms %.2f" % (best.cost, np.sqrt((r ** 2).mean())), "zr W nn rm D0", best.x)
