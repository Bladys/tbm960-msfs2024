"""Triangulation de Delaunay sous contraintes, avec scipy (essais hors de Blender)."""
import numpy as np
from scipy.spatial import Delaunay
def tessellate_polygon(*a, **k): raise RuntimeError("absent")
def _o(a, b, c): return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
def _cercle(a, b, c, d):
    m = np.array([[a[0] - d[0], a[1] - d[1], (a[0] - d[0]) ** 2 + (a[1] - d[1]) ** 2], [b[0] - d[0], b[1] - d[1], (b[0] - d[0]) ** 2 + (b[1] - d[1]) ** 2], [c[0] - d[0], c[1] - d[1], (c[0] - d[0]) ** 2 + (c[1] - d[1]) ** 2]]); return np.linalg.det(m)
def delaunay_2d_cdt(verts, edges, faces, sortie, eps=1e-6):
    P = np.array(verts, float); cle = {}; idx = np.zeros(len(P), int); U = []; ori = []
    for i, p in enumerate(P):
        k = (round(p[0] / 2e-5), round(p[1] / 2e-5)); j = next((cle[q] for q in ((k[0] + a, k[1] + b) for a in (0, -1, 1) for b in (0, -1, 1)) if q in cle), None)
        if j is None: j = len(U); cle[k] = j; U.append(p); ori.append([])
        idx[i] = j; ori[j].append(i)
    U = np.array(U); T = set(); E = {}
    def met(a, b, c):
        if _o(U[a], U[b], U[c]) < 0: b, c = c, b
        t = (a, b, c); T.add(t)
        for x, y, z in ((a, b, c), (b, c, a), (c, a, b)): E[(x, y)] = (t, z)
    def ote(t):
        T.discard(t); a, b, c = t
        for e in ((a, b), (b, c), (c, a)):
            if e in E and E[e][0] == t: del E[e]
    for t in Delaunay(U, qhull_options="Qbb Qc Qz Q12 Pp").simplices: met(*map(int, t))
    V = {}
    def poly(L, a, b):                                   # triangule le polygone a-L-b, du cote gauche de a -> b
        if not L: return
        c = 0
        for i in range(1, len(L)):
            if _cercle(U[a], U[b], U[L[c]], U[L[i]]) * (1 if _o(U[a], U[b], U[L[c]]) > 0 else -1) > 0: c = i
        poly(L[:c], a, L[c]); poly(L[c + 1:], L[c], b)
        if abs(_o(U[a], U[b], U[L[c]])) > 1e-12: met(a, b, L[c])
    vo = {}
    def contrainte(a, b):
        if a == b or (a, b) in E or (b, a) in E: return
        A, B = U[a], U[b]; L = np.linalg.norm(B - A); d = (B - A) / L; r = U - A; s = r @ d; h = np.abs(r[:, 0] * d[1] - r[:, 1] * d[0]); m = np.where((h < 1e-6) & (s > 1e-6) & (s < L - 1e-6))[0]
        if len(m): m = m[np.argsort(s[m])]; q = [a, *map(int, m), b]; [contrainte(x, y) for x, y in zip(q, q[1:])]; return
        t = next((t for t in T if a in t and _croise(t, a, b)), None)
        if t is None: return
        x, y = [v for v in t if v != a]
        if _o(A, B, U[x]) < 0: x, y = y, x               # x a gauche, y a droite
        G, D, S = [x], [y], [t]; n = 0
        while n < 10000:
            n += 1; e = E.get((x, y)); e2 = E.get((y, x)); c = next((q for q in (e, e2) if q and q[0] not in S), None)
            if c is None: return
            S.append(c[0]); z = c[1]
            if z == b: break
            if _o(A, B, U[z]) > 0: G.append(z); x = z
            else: D.append(z); y = z
        for q in S: ote(q)
        poly(G, a, b); poly(D[::-1], b, a)
    def _croise(t, a, b):
        x, y = [v for v in t if v != a]; o1, o2 = _o(U[a], U[b], U[x]), _o(U[a], U[b], U[y]); return o1 * o2 < 0 and _o(U[x], U[y], U[a]) * _o(U[x], U[y], U[b]) < 0
    manque = 0
    for a, b in edges: contrainte(int(idx[a]), int(idx[b]))
    for a, b in edges:
        x, y = int(idx[a]), int(idx[b]); manque += x != y and (x, y) not in E and (y, x) not in E
    return U.tolist(), [], [list(t) for t in T], ori, [], manque
