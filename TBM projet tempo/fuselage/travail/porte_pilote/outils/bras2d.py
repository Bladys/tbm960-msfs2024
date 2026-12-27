# -*- coding: utf-8 -*-
"""verification 2D du bras de charniere pendant l'ouverture : plan (p, z) du repere de charniere"""
import numpy as np, math
def cercle(r, a0, a1, n=10): t = np.radians(np.linspace(a0, a1, n)); return [(r * math.cos(v), r * math.sin(v)) for v in t]
BR = {"HAUTE": dict(zs=.469, p0=-.92, plaque=(-.25, 1.60), corps=cercle(.40, 95, 262) + [(.28, -.40), (.62, -.30), (1.16, -.10), (1.18, -.06), (1.18, .43)]),
      "BASSE": dict(zs=.753, p0=-1.34, plaque=(-.72, 1.50), corps=[(-.56, .715), (-.56, .50)] + cercle(.40, 165, 262) + [(.28, -.39), (.62, -.20), (1.03, .16), (1.05, .22), (1.05, .715)])}
if __name__ == "__main__":
    for n, b in BR.items():
        c = np.array(b["corps"]); zs = b["zs"]; pl = np.array([(b["plaque"][0], zs + .012), (b["plaque"][1], zs + .012), (b["plaque"][1], zs + .045), (b["plaque"][0], zs + .045)])
        def dense(Q): Q = np.asarray(Q); return np.concatenate([Q[i] + (Q[(i + 1) % len(Q)] - Q[i]) * np.linspace(0, 1, 40, endpoint=False)[:, None] for i in range(len(Q))])
        P = np.r_[dense(c), dense(pl)]; av, box, dev, lang = 9, 9, 9, 9
        for th in np.radians(np.linspace(0, 119, 239)):
            R = np.stack([P[:, 0] * math.cos(th) - P[:, 1] * math.sin(th), P[:, 0] * math.sin(th) + P[:, 1] * math.cos(th)], 1); a = (R[:, 1] > zs - .06) & (R[:, 1] < zs + .002)
            if a.any(): av = min(av, R[a, 0].min() - b["p0"])
            bo = R[:, 1] <= zs - .06
            if bo.any(): box = min(box, R[bo, 0].min() - b["p0"])
            f = R[:, 0] < b["p0"]
            if f.any(): dev = min(dev, R[f, 1].min() - zs)
        print(n, "marge au bord avant du trou %.3f ; a la paroi %.3f ; devant la poche au-dessus de la peau %.3f ; zmin %.2f ; r max corps %.3f" % (av, box, dev, min((P[:, 0] * math.sin(t) + P[:, 1] * math.cos(t)).min() for t in np.radians(np.linspace(0, 119, 60))), np.linalg.norm(c, axis=1).max()))
