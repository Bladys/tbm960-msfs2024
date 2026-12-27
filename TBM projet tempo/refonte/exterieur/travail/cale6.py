import numpy as np
from scipy.optimize import least_squares
from cam import base, proj
fix = [((.373, .486, -2.908), (388.5, 297.5)), ((.352, .486, -2.908), (440, 297.5)), ((.373, .471, -2.908), (388.5, 336.5)), ((.352, .471, -2.908), (440, 336.5)), ((.343, .486, -2.908), (455, 298)), ((.322, .486, -2.908), (506.5, 298)), ((.343, .471, -2.908), (455, 336.5)), ((.322, .471, -2.908), (506.5, 336.5)),
       ((.292, .511, -2.900), (567.5, 245)), ((.292, .474, -2.902), (567.5, 327.5)), ((.456, .428, -2.861), (231.3, 402)), ((.456, .265, -2.877), (234.7, 736.7)), ((.5105, .3765, -2.878), (120, 512)), ((.5245, .2605, -2.884), (92, 742.5)), ((.517, .342, -2.885), (113, 582))]
best = []
for k0 in range(1, 6):
    P = fix + [((.445 - .0217 * (k0 - 1 + i), .250, -2.888), (335.3 + 44.75 * i, 776 + 1.0 * i)) for i in range(7)]
    X = np.array([c[0] for c in P]); U = np.array([c[1] for c in P], float)
    r = lambda p: np.r_[(proj(p, X) - U).ravel(), p[5] * 100]
    s = min((least_squares(r, [x, y, z, np.pi + 0. if False else 0., -.1, 0, f, cx, cy], x_scale=[.1, .1, .1, .1, .1, .05, 300, 200, 200], max_nfev=600) for x in (.35, .3) for y in (.5, .6) for z in (-3.3, -3.6) for f in (700, 1500) for cx, cy in ((300, 400), (600, 300))), key=lambda s: s.cost); best.append((s.cost, k0, s.x)); d = proj(s.x, X) - U
    print("k0", k0, "cout %.1f" % s.cost, "oeil", s.x[:3].round(3), "angles", np.degrees(s.x[3:6]).round(1), "focale %.0f centre %s" % (s.x[6], s.x[7:].round(0)), "ecart max %.1f" % np.abs(d).max())
c, k0, p = min(best, key=lambda e: e[0]); np.save("cam2b.npy", p)
