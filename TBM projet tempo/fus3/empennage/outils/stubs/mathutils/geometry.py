import numpy as np
def _aire(P): x, y = P[:, 0], P[:, 1]; return .5 * float((x * np.roll(y, -1) - np.roll(x, -1) * y).sum())
def tessellate_polygon(L):
    """decoupe par oreilles, trous relies par des ponts (suffit pour les apercus)"""
    P = []; B = []
    for b in L: q = np.array([[float(p[0]), float(p[1])] for p in b]); B.append((list(range(len(P), len(P) + len(q))), q)); P += q.tolist()
    P = np.array(P); I, q = B[0]; I = I if _aire(q) > 0 else I[::-1]
    for J, h in sorted(B[1:], key=lambda t: -t[1][:, 0].max()):
        J = J if _aire(h) < 0 else J[::-1]; D = np.linalg.norm(P[I][:, None] - P[J][None], axis=2); i, j = np.unravel_index(np.argmin(D), D.shape); I = I[:i + 1] + J[j:] + J[:j + 1] + I[i:]
    T = []; I = list(I); c = lambda a, b, d: (P[b][0] - P[a][0]) * (P[d][1] - P[a][1]) - (P[b][1] - P[a][1]) * (P[d][0] - P[a][0]); g = 0
    while len(I) > 3 and g < 4 * len(I) + 50:
        ok = False
        for k in range(len(I)):
            a, b, d = I[k - 1], I[k], I[(k + 1) % len(I)]
            if c(a, b, d) <= 1e-14: continue
            Q = [i for i in set(I) - {a, b, d}]; X = P[Q]
            if len(Q):
                s1 = (P[b][0] - P[a][0]) * (X[:, 1] - P[a][1]) - (P[b][1] - P[a][1]) * (X[:, 0] - P[a][0]); s2 = (P[d][0] - P[b][0]) * (X[:, 1] - P[b][1]) - (P[d][1] - P[b][1]) * (X[:, 0] - P[b][0]); s3 = (P[a][0] - P[d][0]) * (X[:, 1] - P[d][1]) - (P[a][1] - P[d][1]) * (X[:, 0] - P[d][0])
                if ((s1 > 1e-12) & (s2 > 1e-12) & (s3 > 1e-12)).any(): continue
            T.append((a, b, d)); I.pop(k); ok = True; break
        if not ok: I.pop(0); g += 1
    if len(I) == 3: T.append(tuple(I))
    return T
