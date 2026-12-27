# part couverte par direction (azimut 0 = vu de la gauche de l'avion, 90 = vu du nez, 180 = de la droite, 270 = de la queue), pour quelques commandes du groupe de parc
import sys
sys.path[:0] = ["H:/TBM 980/TBM 960/TBM projet tempo/collisions"]
import numpy as np, controle as c, dessin
from controle import *
titre, pose, _ = next(x for x in CIBLES if x[0] == sys.argv[1]); t = {k: G(dessin.FERME.get(k, {}), v) for k, v in {**dessin.FERME, **pose}.items()}
(P, N, L), (K, M, LK) = dessin.assemble(dessin.AVION + (GP,), t)
for n in sys.argv[2:]:
    k = [i for i, x in enumerate(L) if x == (GP, n)]; ci = np.isin(N, k); q = P[ci].reshape(-1, 3); lo, hi = q.min(0), q.max(0); ce, de = (lo + hi) / 2, np.linalg.norm(hi - lo) / 2 * 1.03
    print(n, "de", lo.round(1), "a", hi.round(1)); pr = lambda T: np.flatnonzero(((T.min(1) < hi + 79) & (T.max(1) > lo - 79)).all(1)); s1, w1 = pr(P), pr(K); P1, K1, c1 = P[s1], K[w1], ci[s1]
    for el in (0, 25, 50):
        R = []
        for az in range(0, 360, 30):
            d = az_el(az, el); v = regard(d); s = serre(P1, v, ce, de); w = serre(K1, v, ce, de); D, T = prof(P1[s].reshape(-1, 9), v, ce, de, 160, 160, True, "c"); m = (T >= 0) & c1[s[np.maximum(T, 0)]]; nb = int(m.sum())
            if nb < 15: R.append("%3d :    -     " % az); continue
            x = 0
            if len(w): E, U = prof(K1[w].reshape(-1, 9), v, ce, de, 160, 160, True, "c"); x = int((m & (E < D - .05)).sum())
            R.append("%3d : %3d %%/%5d" % (az, 100 * x / nb, nb))
        print("   hauteur %2d deg  " % el, " | ".join(R), flush=True)
