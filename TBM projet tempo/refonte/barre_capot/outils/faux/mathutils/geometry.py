import numpy as np


def tessellate_polygon(polys):
    """Decoupe par oreilles, trous rattaches par un pont ; indices dans la liste de tous les sommets mis bout a bout."""
    P = [tuple(float(x) for x in q)[:2] for p in polys for q in p]; o = 0; L = []
    for p in polys: L.append(list(range(o, o + len(p)))); o += len(p)
    ar = lambda c: sum(P[a][0] * P[b][1] - P[b][0] * P[a][1] for a, b in zip(c, c[1:] + c[:1])); c = L[0] if ar(L[0]) > 0 else L[0][::-1]
    for h in L[1:]:
        h = h if ar(h) < 0 else h[::-1]; i, j = min(((i, j) for i in range(len(c)) for j in range(len(h))), key=lambda q: (P[c[q[0]]][0] - P[h[q[1]]][0]) ** 2 + (P[c[q[0]]][1] - P[h[q[1]]][1]) ** 2); c = c[:i + 1] + h[j:] + h[:j + 1] + c[i:]
    X = lambda a, b, d: (P[b][0] - P[a][0]) * (P[d][1] - P[a][1]) - (P[b][1] - P[a][1]) * (P[d][0] - P[a][0]); T = []; g = 0
    while len(c) > 3 and g < 9999:
        for k in range(len(c)):
            g += 1; a, b, d = c[k - 1], c[k], c[(k + 1) % len(c)]
            if X(a, b, d) <= 1e-12 and len(c) > 4: continue
            if any(q not in (a, b, d) and P[q] not in (P[a], P[b], P[d]) and X(a, b, q) >= 0 and X(b, d, q) >= 0 and X(d, a, q) >= 0 for q in c): continue
            T.append((a, b, d)); c = c[:k] + c[k + 1:]; break
        else: break
    return T + [tuple(c[:3])]
