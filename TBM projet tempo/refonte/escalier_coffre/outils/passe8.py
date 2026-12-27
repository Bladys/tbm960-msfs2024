# passe 8 (une seule fois) : sens des faces des coques ouvertes (tapis des marches, plancher et parois du coffre)
D = "refonte/escalier_coffre/"
f = D + "essai_coffre.py"; s = open(f, encoding="utf-8").read(); a = s.index("def oriente(p):"); b = s.index("def ouvre(p,"); s = s[:a] + '''def oriente(p):
    """met les faces de chaque volume vers le dehors : le sens est accorde de voisine en voisine par les aretes communes, puis le signe du volume tranche, corps par corps."""
    v = np.asarray(p.v, float); ids = np.unique(np.round(v * 1e4 + .137).astype(np.int64), axis=0, return_inverse=True)[1].ravel(); n = len(p.f); E = {}; vois = [[] for _ in range(n)]
    for i, f in enumerate(p.f):
        for a, b in zip(f, (*f[1:], f[0])):
            a, b = int(ids[a]), int(ids[b])
            if a != b: E.setdefault((min(a, b), max(a, b)), []).append((i, a < b))
    for q in E.values():
        if len(q) == 2: (i, r), (j, t) = q; vois[i].append((j, int(r == t))); vois[j].append((i, int(r == t)))      # deux voisines bien tournees parcourent leur arete en sens contraire
    x = [-1] * n
    for i0 in range(n):
        if x[i0] >= 0: continue
        x[i0] = 0; pile = [i0]; g = [i0]
        while pile:
            i = pile.pop()
            for j, k in vois[i]:
                if x[j] < 0: x[j] = x[i] ^ k; pile.append(j); g.append(j)
        c = v[sorted({i for k in g for i in p.f[k]})].mean(0); t = 0.0
        for k in g: q = v[list(p.f[k])] - c; t += (-1 if x[k] else 1) * float(np.einsum("ij,ij->", np.broadcast_to(q[0], q[1:-1].shape), np.cross(q[1:-1], q[2:])))
        if t < 0:
            for k in g: x[k] ^= 1
    for i in range(n):
        if x[i]: p.f[i] = tuple(p.f[i])[::-1]; p.uv[i] = list(p.uv[i])[::-1]
    return p


''' + s[b:]; open(f, "w", encoding="utf-8", newline="\n").write(s)
f = D + "essai_escalier.py"; s = open(f, encoding="utf-8").read(); v = '[(j * m + t, (j + 1) * m + t, (j + 1) * m + t + 1, j * m + t + 1) for j in range(3) for t in range(m - 1)], [[(S[j + e][0], d[t + f]) for e, f in ((0, 0), (1, 0), (1, 1), (0, 1))] for j in range(3) for t in range(m - 1)], "antiderapant")'
assert s.count(v) == 1; s = s.replace(v, '[(j * m + t, j * m + t + 1, (j + 1) * m + t + 1, (j + 1) * m + t) for j in range(3) for t in range(m - 1)], [[(S[j + e][0], d[t + f]) for e, f in ((0, 0), (0, 1), (1, 1), (1, 0))] for j in range(3) for t in range(m - 1)], "antiderapant")'); open(f, "w", encoding="utf-8", newline="\n").write(s); print("passe 8 posee")
