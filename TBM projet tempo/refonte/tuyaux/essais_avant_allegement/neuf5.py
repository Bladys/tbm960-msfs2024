# -*- coding: utf-8 -*-
"""Brouillon 5, ajoute a la fin de pieces_alentour.py : plus aucune coque ouverte dans les pieces de l'air et des fluides."""
# >>> debut
def _sans_bord(p):
    """Ferme les coques ouvertes d'une piece : deux bords jumeaux sont relies par une bande, un long ruban recoit son dessous, un petit bord seul un fond. Le simulateur ne dessine pas une face vue de dos ; un fond pose contre une tole disparait au tri des faces cachees."""
    V = np.asarray(p.v, float); _, inv = np.unique(np.round(V, 5), axis=0, return_inverse=True); inv = np.asarray(inv).ravel(); E, mat = {}, {}
    for f, m in zip(p.f, p.m):
        for a, b in zip(f, f[1:] + f[:1]):
            k = (int(inv[a]), int(inv[b]))
            if k[0] != k[1]: E.setdefault((min(k), max(k)), []).append((k, a, b, m))
    suite = {}
    for q in E.values():
        if len(q) == 1: (a, b), i, j, m = q[0]; suite.setdefault(b, []).append((a, j, m))                                  # sens inverse du bord : celui du fond
    B = []
    while suite:
        a0 = next(iter(suite)); a, c, m = a0, [], None
        while a in suite:
            L = suite[a]; b, i, m = L.pop()
            if not L: del suite[a]
            c.append(i); a = b
            if a == a0: break
        if a == a0 and len(c) > 2: X = V[c]; g = X.mean(0); B.append(dict(c=c, m=m, g=g, r=float(np.linalg.norm(X - g, axis=1).mean()), n=norme(np.cross(X - g, np.roll(X, -1, 0) - g).sum(0))))
    vus, F, UV, M, u0 = set(), [], [], [], 20000.0
    for i, a in enumerate(B):
        if i in vus: continue
        vus.add(i); L = [(np.linalg.norm(a["g"] - b["g"]), j) for j, b in enumerate(B) if j not in vus and len(b["c"]) == len(a["c"]) and abs(a["n"] @ b["n"]) > .9 and np.linalg.norm(a["g"] - b["g"]) < .5 * min(a["r"], b["r"]) and .01 < abs(a["r"] - b["r"]) < .6 * max(a["r"], b["r"])]
        if L:
            j = min(L)[1]; vus.add(j); c, d = a["c"], B[j]["c"]; n = len(c); k = int(np.argmin([sum(np.linalg.norm(V[c[t]] - V[d[(k - t) % n]]) for t in range(n)) for k in range(n)])); w = float(np.linalg.norm(V[c[0]] - V[d[k]]))
            for t in range(n): e = float(np.linalg.norm(V[c[(t + 1) % n]] - V[c[t]])); F.append((c[t], c[(t + 1) % n], d[(k - t - 1) % n], d[(k - t) % n])); UV.append([(u0, 0), (u0 + e, 0), (u0 + e, w), (u0, w)]); M.append(a["m"]); u0 += e
        elif a["r"] > .6:                                                                                                       # long ruban ouvert dessous (levre, joint) : barreaux d'un bord a l'autre
            c = a["c"]; n = len(c); k = int(np.argmin([sum(np.linalg.norm(V[c[t]] - V[c[(k - t) % n]]) for t in range(n)) for k in range(n)])); t0 = next(t for t in range(n) if (k - 2 * t) % n in (0, 1)); w0 = 0.0
            for t in range(t0 + (1 if (k - 2 * t0) % n == 0 else 0), t0 + n // 2 + 1):
                i0, i1, j1, j0 = c[(t - 1) % n], c[t % n], c[(k - t) % n], c[(k - t + 1) % n]; q = [i0, i1, j1, j0]; q = [v for z, v in enumerate(q) if v != q[z - 1]]
                if len(set(q)) < 3: continue
                e, w = float(np.linalg.norm(V[i1] - V[i0])), float(np.linalg.norm(V[i1] - V[j1])); F.append(tuple(q)); UV.append([(u0 + e * (v in (i1, j1)), w * (v in (j0, j1))) for v in q]); M.append(a["m"]); u0 += e + (.0 if len(F) % 60 else 1.0)
        else:
            x = norme(V[a["c"][0]] - a["g"]); y = np.cross(a["n"], x); X = V[a["c"]] - a["g"]; F.append(tuple(a["c"])); UV.append([(u0 + a["r"] + float(q @ x), float(q @ y)) for q in X]); M.append(a["m"])
        u0 += 3 * a["r"] + 1
    p.f = list(p.f) + F; p.uv = list(p.uv) + UV; p.m = list(p.m) + M
    return p


def _fermees(f, quoi=None):
    """La meme fonction, dont les pieces (toutes, ou celles de rang quoi) sortent sans bord libre."""
    def g(*a, **k):
        q = f(*a, **k)
        return tuple(_sans_bord(x) if isinstance(x, Piece) and (quoi is None or i in quoi) else x for i, x in enumerate(q)) if isinstance(q, tuple) else _sans_bord(q) if isinstance(q, Piece) else q
    g.__name__ = f.__name__; g.__doc__ = f.__doc__
    return g


plenum, colliers_prelevement, radiateur_huile, climatisation_droite, equipements_prise = (_fermees(f) for f in (plenum, colliers_prelevement, radiateur_huile, climatisation_droite, equipements_prise))
durites = _fermees(durites, (0, 1, 3))                                                                                         # les tresses (rang 2) sont a la zone des cables
# <<< fin
