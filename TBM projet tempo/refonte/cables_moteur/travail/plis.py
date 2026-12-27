"""plis.py [src=essai|avion] : cassures des cables et tubes de mes pieces : angle entre deux troncons, et recul de la corde (mm) ; au-dessus de 13 degres ou .25 mm on les liste"""
import sys, math
import atelier as AT, numpy as np
MES = set(open("H:/TBM 980/TBM 960/TBM projet tempo/refonte/cables_moteur/travail/remplace_liste.txt").read().strip().split(","))
D = AT.tout(MES); D = D[0] if isinstance(D, tuple) else D; L = []
for nom, p in D.items():
    if nom not in MES: continue
    for t in getattr(p, "tubes", []):
        P = np.asarray(t["P"], float); r = np.asarray(t["r"], float); d = np.diff(P, axis=0); l = np.linalg.norm(d, axis=1); ok = l > 1e-6; d = d[ok] / l[ok][:, None]; l = l[ok]
        if len(d) < 2: continue
        a = np.degrees(np.arccos(np.clip((d[1:] * d[:-1]).sum(1), -1, 1))); f = np.minimum(l[1:], l[:-1]) * np.tan(np.radians(a) / 4) / 2 * 25.4; k = [i for i in range(len(a)) if a[i] > 13 and r[min(i + 1, len(r) - 1)] > .05]
        if k: i = max(k, key=lambda i: a[i]); q = P[i + 1]; L.append((round(float(a[i])), len(k), nom, t["fin"], round(float(r.max()), 3), len(P), tuple(np.round((q[0], q[1], -3.85 - q[2]), 2)), t["qui"][0][:2]))
L.sort(key=lambda x: (x[2], -x[0]))
for x in L: print(*x)
print(len(L), "tubes casses")
