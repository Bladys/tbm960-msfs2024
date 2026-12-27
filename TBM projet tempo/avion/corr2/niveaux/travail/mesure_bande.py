# mesure_bande.py <model> [...] : bord bas de la bande rouge du flanc gauche, de part et d'autre du raccord des deux peintures ; aire de couleur fausse sur la tole
import sys, numpy as np
from gl import *; from rast import *
IN = .0254; F0 = {k: 0.0 for k in ('PORTE_CABINE', 'PORTE_PILOTE', 'TRAPPE_GPU', 'ISSUE_SECOURS', 'TRAPPE_OXYGENE', 'PORTE_COFFRE')}
for M in sys.argv[1:]:
    for l in range(5):
        A = [p for p in G('FUSELAGE', l, M + '/').prims(F0, lambda n: n == 'FUSELAGE_MESH') if p['mat'] in ('TBM960_FUSELAGE_AV', 'TBM960_FUSELAGE_AR')]; R = []
        for a in (-170.7, -170.0):
            Y = np.arange(1.0, 9.0, .02); best = np.full(len(Y), -1e9); rouge = np.zeros(len(Y), bool)
            for p in A:
                P = p['P'][p['I']] / IN; U = p['uv'][p['I']]; k = (P[:, :, 2].min(1) <= a) & (P[:, :, 2].max(1) >= a) & (P[:, :, 0].min(1) > 5) & (P[:, :, 1].max(1) > 0) & (P[:, :, 1].min(1) < 10); P, U = P[k], U[k]; T = tex(p['mat'] + '_ALBD.png', 4096); H = T.shape[0]
                x0, y0 = P[:, 0, 2], P[:, 0, 1]; ax, ay, bx, by = P[:, 1, 2] - x0, P[:, 1, 1] - y0, P[:, 2, 2] - x0, P[:, 2, 1] - y0; D = ax * by - bx * ay; ok = np.abs(D) > 1e-9; P, U, x0, y0, ax, ay, bx, by, D = [z[ok] for z in (P, U, x0, y0, ax, ay, bx, by, D)]
                for i, y in enumerate(Y):
                    u = ((a - x0) * by - bx * (y - y0)) / D; v = (ax * (y - y0) - (a - x0) * ay) / D; m = np.nonzero((u >= -1e-6) & (v >= -1e-6) & (u + v <= 1 + 1e-6))[0]
                    for j in m:
                        w = np.array([1 - u[j] - v[j], u[j], v[j]]); x = w @ P[j, :, 0]
                        if x > best[i]: best[i] = x; t = w @ U[j]; c = T[min(int(t[1] % 1 * H), H - 1), min(int(t[0] % 1 * H), H - 1)]; rouge[i] = c[0] > .4 and c[1] < .25
            R.append(Y[rouge].min() if rouge.any() else np.nan)
        print(M.split('/')[-3], M.split('/')[-1], 'LOD%d bord bas du rouge a -170.7 et -170.0 : %.2f / %.2f, saut %.2f po' % (l, *R, R[1] - R[0]), flush=True)
