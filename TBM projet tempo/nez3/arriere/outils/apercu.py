# -*- coding: utf-8 -*-
"""Apercu sans Blender : construit des pieces des sources avec une fausse bpy, les projette dans les cameras calees, dessine en aplats (peintre) et en contours sur la photo.
apercu.py <sortie> <k> <pieces,separees> <cam:x0,y0,x1,y1> ...   ; pieces : noms de fonctions de pieces_alentour, 'fonction#i' = i-eme partie d'un resultat multiple"""
import sys, os, math, types, time
W = 'C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad'; ICI = W + '/nez3/arriere'
sys.dont_write_bytecode = True
import numpy as np
from unittest.mock import MagicMock


class Matrix:
    @staticmethod
    def Rotation(a, n, axe):
        c, s = math.cos(a), math.sin(a); M = np.eye(4); i, j = {"X": (1, 2), "Y": (2, 0), "Z": (0, 1)}[axe]; M[i, i] = M[j, j] = c; M[i, j] = -s; M[j, i] = s; return M

    @staticmethod
    def Translation(v):
        M = np.eye(4); M[:3, 3] = v; return M


def Vector(v): return np.array(v, float)


def tessellate_polygon(boucles):
    """Oreilles, trous relies au contour par un pont."""
    P = [(float(q[0]), float(q[1])) for b in boucles for q in b]; o = 0; B = []
    for b in boucles: B.append(list(range(o, o + len(b)))); o += len(b)
    A = lambda L: sum(P[L[i]][0] * P[L[(i + 1) % len(L)]][1] - P[L[(i + 1) % len(L)]][0] * P[L[i]][1] for i in range(len(L)))
    E = B[0] if A(B[0]) > 0 else B[0][::-1]
    for t in sorted(B[1:], key=lambda t: -max(P[i][0] for i in t)):
        t = t if A(t) < 0 else t[::-1]; k = max(range(len(t)), key=lambda i: P[t[i]][0]); h = P[t[k]]
        def libre(j):
            q = P[E[j]]
            for L in [E] + [t]:
                for i in range(len(L)):
                    a, b = P[L[i]], P[L[(i + 1) % len(L)]]
                    if a in (q, h) or b in (q, h): continue
                    d1 = (b[0] - a[0]) * (h[1] - a[1]) - (b[1] - a[1]) * (h[0] - a[0]); d2 = (b[0] - a[0]) * (q[1] - a[1]) - (b[1] - a[1]) * (q[0] - a[0]); d3 = (q[0] - h[0]) * (a[1] - h[1]) - (q[1] - h[1]) * (a[0] - h[0]); d4 = (q[0] - h[0]) * (b[1] - h[1]) - (q[1] - h[1]) * (b[0] - h[0])
                    if d1 * d2 < 0 and d3 * d4 < 0: return False
            return True
        for j in sorted(range(len(E)), key=lambda j: math.dist(P[E[j]], h)):
            if libre(j): break
        E = E[:j + 1] + t[k:] + t[:k + 1] + E[j:]
    out = []; L = list(E); g = 0
    while len(L) > 3 and g < 4000:
        g += 1; ok = False
        for i in range(len(L)):
            a, b, c = L[i - 1], L[i], L[(i + 1) % len(L)]; pa, pb, pc = P[a], P[b], P[c]; s = (pb[0] - pa[0]) * (pc[1] - pa[1]) - (pb[1] - pa[1]) * (pc[0] - pa[0])
            if s <= 1e-12:
                if abs(s) <= 1e-12: L.pop(i); ok = True; break
                continue
            if any(d not in (a, b, c) and P[d] not in (pa, pb, pc) and (pb[0] - pa[0]) * (P[d][1] - pa[1]) - (pb[1] - pa[1]) * (P[d][0] - pa[0]) >= 0 and (pc[0] - pb[0]) * (P[d][1] - pb[1]) - (pc[1] - pb[1]) * (P[d][0] - pb[0]) >= 0 and (pa[0] - pc[0]) * (P[d][1] - pc[1]) - (pa[1] - pc[1]) * (P[d][0] - pc[0]) >= 0 for d in L): continue
            out.append((a, b, c)); L.pop(i); ok = True; break
        if not ok: break
    if len(L) == 3: out.append(tuple(L))
    return out


bpy = MagicMock(); mu = types.ModuleType('mathutils'); mu.Matrix = Matrix; mu.Vector = Vector; mg = types.ModuleType('mathutils.geometry'); mg.tessellate_polygon = tessellate_polygon; mb = types.ModuleType('mathutils.bvhtree'); mb.BVHTree = MagicMock(); mu.geometry = mg
sys.modules.update({'bpy': bpy, 'bmesh': MagicMock(), 'mathutils': mu, 'mathutils.geometry': mg, 'mathutils.bvhtree': mb})
SRC = os.environ.get('SRC', ICI + '/src'); sys.path.insert(0, SRC); sys.path.insert(0, ICI + '/outils')
import finitions as FI
from PIL import Image, ImageDraw, ImageFont
import cam as CA


def srgb(x):
    x = np.clip(x, 0, 1); return np.where(x <= .0031308, x * 12.92, 1.055 * x ** (1 / 2.4) - .055)


def pieces(noms):
    import pieces_alentour as PA
    from geo import Piece
    p = Piece()
    for n in noms.split(','):
        f, _, i = n.partition('#'); r = getattr(PA, f)()
        r = r if isinstance(r, (tuple, list)) else (r,)
        for k, q in enumerate(r):
            if i == '' or int(i) == k:
                if hasattr(q, 'f'): p = p + q
    return p


def dessine(p, n, x0, y0, x1, y1, k, fond=(150, 160, 170)):
    """Aplats : faces triees par profondeur."""
    Q = CA.proj(n, p.v); U = (Q[:, :2] - (x0, y0)) * k; w, h = round((x1 - x0) * k), round((y1 - y0) * k); im = Image.new('RGB', (w, h), fond); d = ImageDraw.Draw(im)
    c = CA.CAM[n]; oeil = (np.array(c['C']) - CA.T) / CA.S; L1 = np.array([.45, .85, .25]); L1 = L1 / np.linalg.norm(L1); F = []
    for i, f in enumerate(p.f):
        u = U[list(f)]
        if Q[list(f), 2].min() < 1 or u[:, 0].max() < 0 or u[:, 0].min() > w or u[:, 1].max() < 0 or u[:, 1].min() > h: continue
        q = p.v[list(f)]; nn = np.zeros(3)
        for j in range(1, len(f) - 1): nn += np.cross(q[j] - q[0], q[j + 1] - q[0])
        l = np.linalg.norm(nn)
        if l < 1e-12: continue
        nn /= l; vu = oeil - q.mean(0); vu /= np.linalg.norm(vu)
        if nn @ vu < 0: continue
        F.append((Q[list(f), 2].mean(), i, nn, vu))
    F.sort(key=lambda t: -t[0])
    for z, i, nn, vu in F:
        col, rug, met = FI.F[p.m[i]][:3]; hh = L1 + vu; hh /= np.linalg.norm(hh); e = .30 + .22 * nn[1] + .55 * max(0, nn @ L1) + (.45 if met > .4 else .12) * max(0, nn @ hh) ** (30 if rug < .3 else 12); a = np.array(col) * e * 1.35
        g = tuple(int(255 * v) for v in srgb(a)); d.polygon([tuple(U[j]) for j in p.f[i]], fill=g)
    return im


def contours(p, n, x0, y0, x1, y1, k, im, coul=(255, 0, 200), vis=True):
    """Aretes vives et silhouettes des faces vues, sur la photo."""
    Q = CA.proj(n, p.v); U = (Q[:, :2] - (x0, y0)) * k; d = ImageDraw.Draw(im); c = CA.CAM[n]; oeil = (np.array(c['C']) - CA.T) / CA.S; A = {}
    V = np.round(p.v, 4); cle = {}; idx = [cle.setdefault(tuple(v), len(cle)) for v in V.tolist()]
    for i, f in enumerate(p.f):
        q = p.v[list(f)]; nn = np.zeros(3)
        for j in range(1, len(f) - 1): nn += np.cross(q[j] - q[0], q[j + 1] - q[0])
        l = np.linalg.norm(nn)
        if l < 1e-12: continue
        nn /= l; av = (nn @ (oeil - q.mean(0))) > 0
        for a, b in zip(f, f[1:] + f[:1]): A.setdefault((min(idx[a], idx[b]), max(idx[a], idx[b])), []).append((av, nn, a, b))
    w, h = im.size
    for L in A.values():
        if not any(l[0] for l in L): continue
        if len(L) >= 2 and all(l[0] for l in L) and L[0][1] @ L[1][1] > .82: continue
        a, b = L[0][2], L[0][3]; u, v = U[a], U[b]
        if min(u[0], v[0]) > w or max(u[0], v[0]) < 0 or min(u[1], v[1]) > h or max(u[1], v[1]) < 0: continue
        d.line([tuple(u), tuple(v)], fill=coul, width=1)
    return im


def planche(p, sortie, k, vues, avec_contours=True):
    L = []
    for q in vues:
        z = q.split(':'); n = z[0]; b = tuple(map(float, z[1].split(','))); kk = float(z[2]) if len(z) > 2 else k; ph = CA.photo(n, *b, kk); t = [CA.gradue(ph.copy(), b[0], b[1], kk)]
        if avec_contours: t.append(contours(p, n, *b, kk, ph.copy()))
        t.append(CA.gradue(dessine(p, n, *b, kk), b[0], b[1], kk)); ImageDraw.Draw(t[0]).text((30, 24), n, fill=(255, 0, 0)); L.append(CA.cote(t))
    o = CA.cote(L, vertical=True); o.save(ICI + '/img/' + sortie); print(sortie, o.size, '%d faces' % len(p.f))


if __name__ == '__main__':
    t0 = time.time(); p = pieces(sys.argv[3]); print('construit en %.1f s' % (time.time() - t0)); planche(p, sys.argv[1], float(sys.argv[2]), sys.argv[4:]); print('%.1f s' % (time.time() - t0))
