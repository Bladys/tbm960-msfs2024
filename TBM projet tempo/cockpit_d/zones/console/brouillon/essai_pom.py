import sys; sys.path[:0] = ["H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/console/brouillon", "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/console/outils"]
import numpy as np, mobiles as MO, angles_pom as AP
from forme import raz
base = MO._pas_courbe
for nab, av, ar, f, b in (((40, 80), (8, 3.2), (5, 3.2), .8, .30), ((38, 80), (10, 3.2), (6, 3.0), .8, .30), ((40, 80), (9, 2.6), (6, 2.6), .8, .30)):
    MO.NAB, MO.CAL_AV, MO.CAL_AR = nab, av, ar; MO._pas_courbe = lambda n, a, f=f, b=b: base(n, a, f, b); raz(); p = MO.pommeau(0)[0]; A, P = AP.angles(p); n = sum(len(g) - 2 for g, m in zip(p.f, p.m) if m == "plastique_pommeau"); k = np.argsort(-A)[:8]
    print(nab, av, ar, f, b, ":", n, "triangles ; mediane %.1f, 90 %% %.1f, 99 %% %.1f, max %.1f" % (np.median(A), np.percentile(A, 90), np.percentile(A, 99), A.max()), [(round(float(A[i])), P[i].round(0).tolist()) for i in k], flush=True)
