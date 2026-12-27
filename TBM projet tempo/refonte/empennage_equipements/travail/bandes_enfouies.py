"""python bandes_enfouies.py <npz> : bandes H et N : points passes sous une face de peau (po), a 9 points par triangle"""
import numpy as np, sys
Z = np.load(sys.argv[1]); P, N, K = Z["P"].astype(float), Z["N"].astype(float), Z["K"]; no = [str(x).split("|") for x in Z["noms"]]
S = P[np.isin(K, [i for i, m in enumerate(no) if m[1] == "Q" and "PERDITANCE" not in m[0]])]; c = S.mean(1); R = np.linalg.norm(S - c[:, None], axis=2).max(1); E1, E2 = S[:, 1] - S[:, 0], S[:, 2] - S[:, 0]
b = np.array([(1/3, 1/3), (.6, .2), (.2, .6), (.2, .2), (.05, .05), (.9, .05), (.05, .9), (.5, .48), (.02, .5)])
for i, m in enumerate(no):
    if m[1] not in "HN": continue
    T = P[K == i]; n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); n /= np.linalg.norm(n, axis=1)[:, None] + 1e-20; mal = []; tot = 0
    for t, d in zip(T, n):
        for u, v in b:
            tot += 1; o = t[0] + u * (t[1] - t[0]) + v * (t[2] - t[0]); k = np.nonzero(np.linalg.norm(c - o, axis=1) < R + .1)[0]
            pv = np.cross(d, E2[k]); de = (E1[k] * pv).sum(1); s = o - S[k, 0]
            with np.errstate(all="ignore"): a = (s * pv).sum(1) / de; q = np.cross(s, E1[k]); w = (q @ d) / de; l = (E2[k] * q).sum(1) / de
            g = (abs(de) > 1e-9) & (a >= 0) & (w >= 0) & (a + w <= 1) & (l > 1e-4) & (l < .1)
            if g.any(): mal.append((float(l[g].max()), np.round(o, 1).tolist()))
    mal.sort(key=lambda x: -x[0]); print(m[0], m[1], len(T), "tri ; points enfouis %d sur %d" % (len(mal), tot), [(round(x, 4), y) for x, y in mal[::max(1, len(mal) // 8)]][:9])
