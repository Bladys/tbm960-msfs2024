# -*- coding: utf-8 -*-
"""allege.py : reduit une maille par effondrement de demi-aretes (positions et normales exactes gardees), ecart borne en mm, bords et limite noir/cuir respectes."""
import heapq, numpy as np
def allege(V, N, F, lot, tol, bloque=None, angle=24., bord_tol=.12):
    """V pouces, F triangles, lot : etiquette par face, tol mm. Rend F, lot reduits (memes sommets)."""
    V = np.asarray(V, float) * 25.4; F = [list(map(int, t)) for t in F]; lot = list(map(int, lot)); n = len(V); viv = [True] * len(F); VF = [set() for _ in range(n)]
    for i, t in enumerate(F): [VF[a].add(i) for a in t]
    NN = N / np.linalg.norm(N, axis=1)[:, None]; ca = np.cos(np.radians(np.broadcast_to(angle, n))); tol = np.broadcast_to(np.asarray(tol, float), n); suivis = [[V[i]] for i in range(n)]; Q = np.zeros((n, 4, 4)); vieux = lambda a: a
    def plan(t):
        a, b, c = V[t[0]], V[t[1]], V[t[2]]; x = np.cross(b - a, c - a); l = np.sqrt(x @ x); return x / max(l, 1e-12), l
    for t in F:
        x, l = plan(t)
        if l < 1e-9: continue
        p = np.r_[x, -x @ V[t[0]]]; q = np.outer(p, p) 
        for a in t: Q[a] += q
    E = {}
    def aretes():
        E.clear()
        for i, t in enumerate(F):
            for k in range(3): a, b = t[k], t[(k + 1) % 3]; E.setdefault((min(a, b), max(a, b)), []).append(i)
    aretes(); vif = {}      # voisins par arete vive (bord ou limite)
    for (a, b), f in E.items():
        if len(f) != 2 or lot[f[0]] != lot[f[1]]: vif.setdefault(a, set()).add(b); vif.setdefault(b, set()).add(a)
    fige = np.zeros(n, bool) if bloque is None else np.asarray(bloque).copy(); [fige.__setitem__(a, True) for a, s in vif.items() if len(s) != 2]; BP = {a: [V[a]] for a in vif}
    def cout(a, b): p = np.r_[V[b], 1]; return max(p @ (Q[a]) @ p, 0) + 1e-4 * ((V[a] - V[b]) ** 2).sum() * 1e-2
    def dseg(P, a, b): d = b - a; k = np.clip(((P - a) @ d) / max(d @ d, 1e-12), 0, 1); return np.linalg.norm(P - a - k[:, None] * d, axis=1).max()
    def dist(P, tri):
        """plus grande distance des points P a l'eventail tri (approx. plan + bord)"""
        D = np.full(len(P), 1e9)
        for t in tri:
            a, b, c = V[t[0]], V[t[1]], V[t[2]]; ab, ac, p = b - a, c - a, P - a; g11, g12, g22 = ab @ ab, ab @ ac, ac @ ac; q = g11 * g22 - g12 ** 2 + 1e-15; d1, d2 = p @ ab, p @ ac; u, w = (g22 * d1 - g12 * d2) / q, (g11 * d2 - g12 * d1) / q; ins = (u >= 0) & (w >= 0) & (u + w <= 1); r = p - u[:, None] * ab - w[:, None] * ac; d = np.where(ins, np.linalg.norm(r, axis=1), 1e9)
            for o, e in ((a, ab), (a, ac), (b, c - b)): s = P - o; k = np.clip((s @ e) / max(e @ e, 1e-12), 0, 1); d = np.minimum(d, np.linalg.norm(s - k[:, None] * e, axis=1))
            D = np.minimum(D, d)
        return D.max()
    def vois(a): return {x for i in VF[a] for x in F[i]} - {a}
    def essai(a, b):
        if fige[a]: return None
        if a in vif:
            if b not in vif[a]: return None
            o = next((x for x in vif[a] if x != b), None)
            if o is None or dseg(np.array(BP[a]), V[o], V[b]) > bord_tol: return None
        com = [i for i in VF[a] if b in F[i]]; reste = [i for i in VF[a] if b not in F[i]]
        if not reste or len(vois(a) & vois(b)) != len(com): return None
        neuf = []
        for i in reste:
            t = [b if x == a else x for x in F[i]]; x, l = plan(t)
            if l < 1e-4: return None
            if min(x @ NN[k] - (ca[k] if lot[i] % 2 == 0 else .2) for k in t) < 0: return None
            e = max(np.linalg.norm(V[t[k]] - V[t[k - 1]]) for k in range(3))
            if l / e ** 2 < .03 and l / e ** 2 < .5 * plan(F[i])[1] / max(np.linalg.norm(V[F[i][k]] - V[F[i][k - 1]]) for k in range(3)) ** 2: return None
            neuf.append(t)
        if dist(np.array(suivis[a]), neuf) > tol[a]: return None
        return com, reste
    H = [(cout(a, b), a, b, 0, 0) for (x, y) in E for a, b in ((x, y), (y, x))]; heapq.heapify(H); ver = [0] * n
    while H:
        c, a, b, va, vb = heapq.heappop(H)
        if va != ver[a] or vb != ver[b] or not VF[a] or not VF[b]: continue
        r = essai(a, b)
        if r is None: continue
        com, reste = r
        if a in vif:
            o = next(x for x in vif[a] if x != b); vif[o].discard(a); vif[o].add(b); vif[b].discard(a); vif[b].add(o); BP[b] = BP[b] + BP[a]; BP[o] = BP[o] + BP[a]; vif.pop(a)
        for i in com: [VF[x].discard(i) for x in F[i]]; viv[i] = False
        for i in reste: F[i] = [b if x == a else x for x in F[i]]; VF[b].add(i)
        VF[a] = set(); Q[b] += Q[a]; pts = suivis[a]; w = vois(b); near = sorted(w, key=lambda k: ((V[k] - V[a]) ** 2).sum())[:3]; [suivis.__setitem__(k, suivis[k] + pts) for k in [b] + near]; ver[b] += 1
        for k in w: ver[k] += 0; heapq.heappush(H, (cout(k, b), k, b, ver[k], ver[b])); heapq.heappush(H, (cout(b, k), b, k, ver[b], ver[k]))
    g = np.array(viv); return np.array(F)[g], np.array(lot)[g]
