def aligne(p):
    """tourne la carte de chaque ilot pour que ses plus longues aretes suivent la grille des pixels : en biais, un chanfrein plus etroit qu'un pixel est rendu en dents de corde."""
    n = len(p.f); v = np.asarray(p.v, float); ids = np.unique(np.round(v * 1e4 + .137).astype(np.int64), axis=0, return_inverse=True)[1].ravel(); E = {}; pere = list(range(n)); N = np.zeros((n, 3))
    def racine(i):
        while pere[i] != i: pere[i] = pere[pere[i]]; i = pere[i]
        return i
    for i, f in enumerate(p.f):
        q = v[list(f)]; w = np.cross(q[1:-1] - q[0], q[2:] - q[0]).sum(0); N[i] = w / max(np.linalg.norm(w), 1e-12)
        for k in range(len(f)):
            a, b = int(ids[f[k]]), int(ids[f[(k + 1) % len(f)]])
            if a != b: E.setdefault((min(a, b), max(a, b)), []).append((i, k, a < b))
    interne = set()
    for q in E.values():
        for x in range(len(q)):
            for y in range(x + 1, len(q)):
                (i, k, s), (j, l, t) = q[x], q[y]; a, b, c, d = p.uv[i][k], p.uv[i][(k + 1) % len(p.f[i])], p.uv[j][l], p.uv[j][(l + 1) % len(p.f[j])]
                if s == t: c, d = d, c
                if i != j and max(abs(a[0] - d[0]), abs(a[1] - d[1]), abs(b[0] - c[0]), abs(b[1] - c[1])) < 2e-4:
                    pere[racine(i)] = racine(j)
                    if N[i] @ N[j] > .985: interne |= {(i, k), (j, l)}      # arete lisse : elle ne marque rien
    G = {}
    for i in range(n): G.setdefault(racine(i), []).append(i)
    uv = list(p.uv)
    for g in G.values():
        U = [np.asarray(uv[i], float) for i in g]; S = np.array([[*u[k], *u[(k + 1) % len(u)]] for i, u in zip(g, U) for k in range(len(u)) if (i, k) not in interne]).reshape(-1, 4); d = S[:, 2:] - S[:, :2]; l = np.linalg.norm(d, axis=1); d, l = d[l > 1e-6], l[l > 1e-6]
        if not len(l): continue
        t = np.degrees(np.arctan2(d[:, 1], d[:, 0])) % 90.0; c = t[l > .3 * l.max()]; e = np.abs((t[None] - c[:, None] + 45.0) % 90.0 - 45.0); s = (l * l * np.clip(1 - e / 1.5, 0, 1)).sum(1); k = int(s.argmax())
        if s[k] < .2 * (l * l).sum(): continue
        w = c[k] if c[k] < 45 else c[k] - 90.0; m = np.abs((t - c[k] + 45.0) % 90.0 - 45.0) < 1.5; w += float((((t[m] - c[k] + 45.0) % 90.0 - 45.0) * l[m] ** 2).sum() / (l[m] ** 2).sum())
        if abs(w) < .1: continue
        a = math.radians(-w); R = np.array([[math.cos(a), math.sin(a)], [-math.sin(a), math.cos(a)]]); o = np.concatenate(U).mean(0)
        for i, u in zip(g, U): uv[i] = [tuple(x) for x in (u - o) @ R + o]
    p.uv = uv; return p



