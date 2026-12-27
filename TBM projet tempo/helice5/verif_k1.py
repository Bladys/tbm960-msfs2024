# -*- coding: utf-8 -*-
"""Compare le modele de l'helice a cinq pales aux paliers mesures le 24/12 a 17 h 48 (candidate 0.7.0, avec CFD)."""
import sys, csv, numpy as np
sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/helice5")
from optimise_cfd import *
K = dict(AR=4.5, pente=3.1, rat=.659, pw=4., ks=2., cd0=.0069, e=.70, thr=.971)
f = "H:/TBM 980/TBM 960/TBM projet tempo/enregistreur/fadec_K1_pas.csv"; L = list(csv.reader(open(f, encoding="utf-8"), delimiter=";")); print(L[0][:14])
X = np.array([[float(x) for x in r[:14]] for r in L[1:] if len(r) == len(L[0])]); n = L[0]; ig = {k: i for i, k in enumerate(n)}
for t in (5.5, 15.5, 25.5, 35.5, 45.5, 50, 52, 54, 59.5, 74, 80, 82, 84, 87):
    r = X[np.argmin(abs(X[:, 0] - t))]; q, np_, T, be = r[ig["ENG TORQUE:1"]], r[ig["PROP RPM:1"]], r[ig["PROP THRUST:1"]], r[ig["PROP BETA:1"]]
    tq, bq, dq = equilibre(0, q, np_, **K); tb, qb, db = equilibre(0, None, np_, beta=be, **K)
    G = np.linspace(0, 90, 181); FQ = np.array([o.forces(g * kt, np_, be, **K)[1] - q for g in G]); i = np.where((FQ[:-1] < 0) & (FQ[1:] >= 0) | (FQ[:-1] > 0) & (FQ[1:] <= 0))[0]
    s = "; ".join("air %.0f kt -> poussee %.0f, inc %.1f" % (G[j], *np.array(o.forces(G[j] * kt, np_, be, **K))[[0, 2]]) for j in i)
    print("%5.1f s  Np %4.0f  couple %5.1f %%  pas %5.1f  poussee %5.0f | modele a ce couple : poussee %5.0f, pas %5.1f, air %.0f kt | a ce pas : poussee %5.0f couple %5.1f %% air %.0f | %s" % (r[0], np_, q / 24.42, be, T, tq, bq, dq, tb, qb / 24.42, db, s))
