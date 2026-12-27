# -*- coding: utf-8 -*-
"""Petites formes neuves : (sommets, normales, triangles) en pouces, dans un repere local. Faces tournees vers l'exterieur (sens trigonometrique vu de dehors)."""
import math
import numpy as np


def repere(o, z, x):
    z = np.array(z, float); z /= np.linalg.norm(z); x = np.array(x, float); x -= z * (x @ z); x /= np.linalg.norm(x); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = x, np.cross(z, x), z, o; return M

def tra(x, y, z): M = np.eye(4); M[:3, 3] = x, y, z; return M

def rot(axe, deg):
    """rotation autour d'un axe local ('X','Y','Z' ou vecteur)."""
    u = {"X": (1, 0, 0), "Y": (0, 1, 0), "Z": (0, 0, 1)}.get(axe, axe) if isinstance(axe, str) else axe; u = np.array(u, float); u /= np.linalg.norm(u); a = math.radians(deg); K = np.array([[0, -u[2], u[1]], [u[2], 0, -u[0]], [-u[1], u[0], 0]]); M = np.eye(4); M[:3, :3] = np.eye(3) + math.sin(a) * K + (1 - math.cos(a)) * K @ K; return M


def _plat(T):
    """triangles (n,3,3) -> forme a normales de face."""
    T = np.asarray(T, float).reshape(-1, 3, 3); n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); l = np.linalg.norm(n, axis=1); T, n, l = T[l > 1e-9], n[l > 1e-9], l[l > 1e-9]; n = n / l[:, None]; return T.reshape(-1, 3), np.repeat(n, 3, 0), np.arange(3 * len(T)).reshape(-1, 3)

def fusion(*L):
    V, N, F, k = [], [], [], 0
    for v, n, f in L: V.append(v); N.append(n); F.append(f + k); k += len(v)
    return np.vstack(V), np.vstack(N), np.vstack(F)

def place(M, F):
    v, n, f = F; R = M[:3, :3]; v2 = v @ R.T + M[:3, 3]; n2 = n @ R.T
    return (v2, n2, f) if np.linalg.det(R) > 0 else (v2, n2, f[:, ::-1])


def aire(P): P = np.asarray(P, float); return .5 * float(np.sum(P[:, 0] * np.roll(P[:, 1], -1) - np.roll(P[:, 0], -1) * P[:, 1]))

def triangule(P):
    """oreilles ; P : contour simple, sens trigonometrique. Rend des triplets d'indices."""
    P = np.asarray(P, float); L = list(range(len(P))); T = []; k = 0
    cr = lambda a, b, c: (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
    while len(L) > 3 and k < 5000:
        k += 1; ok = False
        for i in range(len(L)):
            a, b, c = L[i - 1], L[i], L[(i + 1) % len(L)]
            if cr(P[a], P[b], P[c]) <= 1e-12: continue
            if any(cr(P[a], P[b], P[q]) > -1e-12 and cr(P[b], P[c], P[q]) > -1e-12 and cr(P[c], P[a], P[q]) > -1e-12 for q in L if q not in (a, b, c)): continue
            T.append((a, b, c)); L.pop(i); ok = True; break
        if not ok: L.pop(min(range(len(L)), key=lambda i: abs(cr(P[L[i - 1]], P[L[i]], P[L[(i + 1) % len(L)]]))))
    T.append(tuple(L)); return T

def rentre(P, d):
    """contour convexe ou presque, rentre de d (moyenne des normales)."""
    P = np.asarray(P, float); e = np.roll(P, -1, 0) - P; e /= np.linalg.norm(e, axis=1)[:, None]; n = np.c_[-e[:, 1], e[:, 0]]; m = np.roll(n, 1, 0); b = n + m; b /= np.maximum((b * n).sum(1), .3)[:, None]; return P + b * d

def prisme(P, z0, z1, ch=0., dessous=True):
    """contour P (x,y) sens trigonometrique vu de +Z, entre z0 et z1 ; ch : chanfrein du dessus."""
    P = np.asarray(P, float); P = P if aire(P) > 0 else P[::-1]; Q = rentre(P, ch) if ch else P; n = len(P); A = np.c_[P, np.full(n, z0)]; B = np.c_[P, np.full(n, z1 - ch)]; C = np.c_[Q, np.full(n, z1)]; T = []
    for i in range(n):
        j = (i + 1) % n; T += [(A[i], A[j], B[j]), (A[i], B[j], B[i])]
        if ch: T += [(B[i], B[j], C[j]), (B[i], C[j], C[i])]
    k = triangule(P); T += [(C[a], C[b], C[c]) for a, b, c in k]
    if dessous: T += [(A[a], A[c], A[b]) for a, b, c in k]
    return _plat(T)

def boite(lx, ly, z0, z1, ch=0., cx=0., cy=0., dessous=True): a, b = lx / 2, ly / 2; return prisme([(cx - a, cy - b), (cx + a, cy - b), (cx + a, cy + b), (cx - a, cy + b)], z0, z1, ch, dessous)

def rond(r, n=16, cx=0., cy=0., ph=0.): return [(cx + r * math.cos(2 * math.pi * k / n + ph), cy + r * math.sin(2 * math.pi * k / n + ph)) for k in range(n)]

def tour(profil, n=16, a0=0., a1=360., lisse=35.):
    """revolution autour de Z d'un profil [(r, z)] parcouru du bas vers le haut par l'exterieur ; aretes vives au-dela de `lisse` degres."""
    G = np.array(profil, float); ferme = abs(a1 - a0) >= 360; w = np.radians(np.linspace(a0, a1, n + 1)); d = np.diff(G, axis=0); l = np.linalg.norm(d, axis=1); d = d / np.maximum(l, 1e-12)[:, None]; ns = np.c_[d[:, 1], -d[:, 0]]; V, N, F = [], [], []; c, s = np.cos(w), np.sin(w)
    for i in range(len(d)):
        if l[i] < 1e-9: continue
        na = nb = ns[i]
        if i and l[i - 1] > 1e-9 and d[i] @ d[i - 1] > math.cos(math.radians(lisse)): na = ns[i] + ns[i - 1]
        if i < len(d) - 1 and l[i + 1] > 1e-9 and d[i] @ d[i + 1] > math.cos(math.radians(lisse)): nb = ns[i] + ns[i + 1]
        na, nb = na / np.linalg.norm(na), nb / np.linalg.norm(nb); k = sum(map(len, V)); (ra, za), (rb, zb) = G[i], G[i + 1]
        V.append(np.vstack([np.c_[ra * c, ra * s, np.full(n + 1, za)], np.c_[rb * c, rb * s, np.full(n + 1, zb)]])); N.append(np.vstack([np.c_[na[0] * c, na[0] * s, np.full(n + 1, na[1])], np.c_[nb[0] * c, nb[0] * s, np.full(n + 1, nb[1])]]))
        for j in range(n):
            a, b, e, f = k + j, k + j + 1, k + n + 1 + j, k + n + 2 + j
            if ra > 1e-9: F.append((a, b, f))
            if rb > 1e-9: F.append((a, f, e))
    return np.vstack(V), np.vstack(N), np.array(F, int)

def cylindre(r, z0, z1, n=16, ch=0., bas=True, haut=True):
    p = ([(0, z0)] if bas else []) + [(r, z0), (r, z1 - ch)] + ([(r - ch, z1)] if ch else []) + ([(0, z1)] if haut else []); return tour(p, n)

def tige(z0, z1, r0, r1, n=12, boule=True):
    """tige conique, bout arrondi."""
    p = [(0, z0), (r0, z0)]
    if boule: p += [(r1 * math.cos(b), z1 - r1 + r1 * math.sin(b)) for b in np.radians((0, 30, 60, 90))]
    else: p += [(r1, z1), (0, z1)]
    return tour(p, n)


def uv(F, ech=.025):
    """UV par projection sur le plan le plus en face, jamais degenere. 1 = 40 pouces, l'echelle de avion/src/verres_uv.py pour les matieres sans image : il ne touche alors plus a ces modeles."""
    v, n, f = F; k = np.abs(n).argmax(1); a, b = np.where(k == 0, 1, 0), np.where(k == 2, 1, 2); i = np.arange(len(v)); return np.c_[v[i, a], v[i, b]] * ech + .5
