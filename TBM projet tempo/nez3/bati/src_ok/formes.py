# -*- coding: utf-8 -*-
"""Formes communes au moteur, a son entourage et au capot : tubes coudes, gaines, colliers, connecteurs, boulonnerie.

Repere commun avec l'helice : x droite vu de face (= cote gauche de l'avion), y haut, z = a vers le nez.
  s = distance derriere le bord arriere du cone (a = -3,85 - s)
  e = distance derriere la face de la bride d'helice (a = -3,66 - e)
Angle theta antihoraire vu de face : 0 = cote gauche de l'avion, 90 = haut, 180 = cote droit, 270 = bas."""
import math
import numpy as np
from geo import *

A_S, A_E = -3.85, -3.66


def ps(x, y, s):
    """Point donne par sa distance s derriere le cone."""
    return (x, y, A_S - s)


def pe(x, y, e):
    """Point donne par sa distance e derriere la bride d'helice."""
    return (x, y, A_E - e)


def pol(R, th, e):
    """Point en coordonnees cylindriques autour de l'axe moteur."""
    return (*polaire(R, th), A_E - e)


def norme(v):
    v = np.asarray(v, float); return v / max(np.linalg.norm(v), 1e-12)


def repere(p, z, x=None):
    """Matrice 4x4 : origine p, axe Z local suivant z, X local au plus pres de x."""
    z = norme(z)
    if x is None:
        x = (0, 1, 0) if abs(z[1]) < .9 else (0, 0, 1)
    x = np.asarray(x, float); x = norme(x - (x @ z) * z); y = np.cross(z, x)
    M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = x, y, z, p
    return M


def radial(e, th, R=0.0, tourne=0.0):
    """Z local vers l'exterieur, X local vers l'arriere, Y local dans le sens de theta."""
    return repere(pol(R, th, e), (*polaire(1, th), 0), (0, 0, -1)) @ rot("Z", tourne)


def axial(e, R, th, vers="av", tourne=0.0):
    """Z local vers le nez ('av') ou vers l'arriere ('ar'), X local radial."""
    return repere(pol(R, th, e), (0, 0, 1 if vers == "av" else -1), (*polaire(1, th), 0)) @ rot("Z", tourne)


def rev(profil, n=64, fin="acier", **k):
    """Revolution autour de l'axe moteur, profil [(e, R)]."""
    return revolution([(A_E - e, r) for e, r in profil], n, fin, **k)


def rev_s(profil, n=64, fin="acier", **k):
    return revolution([(A_S - s, r) for s, r in profil], n, fin, **k)


# ------------------------------------------------------------------ contours plans
def enveloppe(cercles, n=20):
    """Contour convexe entourant des cercles [(x, y, r)]."""
    pts = [(x + r * math.cos(2 * math.pi * i / n), y + r * math.sin(2 * math.pi * i / n)) for x, y, r in cercles for i in range(n)]
    P = sorted(set((round(a, 5), round(b, 5)) for a, b in pts))

    def moitie(Q):
        h = []
        for q in Q:
            while len(h) > 1 and (h[-1][0] - h[-2][0]) * (q[1] - h[-2][1]) - (h[-1][1] - h[-2][1]) * (q[0] - h[-2][0]) <= 1e-9:
                h.pop()
            h.append(q)
        return h
    b, t = moitie(P), moitie(P[::-1])
    return b[:-1] + t[:-1]


def adouci(poly, R, pas=22.5):
    """Arrondit les coins d'un polygone ; R : rayon unique ou un par coin."""
    m = len(poly); out = []
    for i in range(m):
        r = R[i] if hasattr(R, "__len__") else R
        a, b, c = (np.array(poly[(i + k) % m], float) for k in (-1, 0, 1)); u, v = a - b, c - b; lu, lv = np.linalg.norm(u), np.linalg.norm(v); u /= lu; v /= lv
        ang = math.acos(np.clip(u @ v, -1, 1))
        if r < 1e-4 or ang > math.pi - .02:
            out.append(tuple(b)); continue
        d = min(r / math.tan(ang / 2), .49 * lu, .49 * lv); r = d * math.tan(ang / 2)
        o = b + norme(u + v) * r / math.sin(ang / 2); p0, p1 = b + u * d - o, b + v * d - o; t0 = math.atan2(p0[1], p0[0]); dt = (math.atan2(p1[1], p1[0]) - t0 + math.pi) % (2 * math.pi) - math.pi
        k = max(1, math.ceil(abs(math.degrees(dt)) / pas))
        out += [(o[0] + r * math.cos(t0 + dt * j / k), o[1] + r * math.sin(t0 + dt * j / k)) for j in range(k + 1)]
    return out


def rect(l, h, r=0.0, cx=0.0, cy=0.0, pas=22.5):
    return adouci([(cx - l / 2, cy - h / 2), (cx + l / 2, cy - h / 2), (cx + l / 2, cy + h / 2), (cx - l / 2, cy + h / 2)], r, pas)


def rentre(c, d):
    """Contour ferme decale vers l'interieur de d."""
    P = np.asarray(c, float)
    if aire(P) < 0:
        P = P[::-1]
    e = np.roll(P, -1, 0) - P; e /= np.maximum(np.linalg.norm(e, axis=1), 1e-9)[:, None]; n = np.stack([-e[:, 1], e[:, 0]], 1); m = n + np.roll(n, 1, 0)
    m /= np.maximum((m * n).sum(1), .35)[:, None]
    return [tuple(q) for q in P + m * d]


def bloc(contour, z0, z1, c=.06, fin="acier", bas=0.0, trous=(), fin_haut=None):
    """Extrusion a aretes superieures chanfreinees (c) ; bas : chanfrein du dessous."""
    P = [tuple(q) for q in contour]
    if aire(P) < 0:
        P = P[::-1]
    Q = rentre(P, c); B = rentre(P, bas) if bas else P; m = len(P); p = Piece()
    if c <= 0:
        return extrusion(P, z0, z1, trous, fin)
    niveaux = ([(z0, B)] if bas else []) + [(z0 + bas, P), (z1 - c, P), (z1, Q)]
    V = [(x, y, z) for z, C in niveaux for x, y in C]; F, UV = [], []; hz = 0.0
    for k in range(len(niveaux) - 1):
        dz = max(niveaux[k + 1][0] - niveaux[k][0], c * .7); arc = 0.0; dec = 3000.0
        for i in range(m):
            j = (i + 1) % m; l = math.dist(P[i], P[j])
            if arc > 9.0:
                arc = 0.0; dec += 40.0
            F.append((k * m + i, k * m + j, (k + 1) * m + j, (k + 1) * m + i)); UV.append([(dec + arc, hz), (dec + arc + l, hz), (dec + arc + l, hz + dz), (dec + arc, hz + dz)]); arc += l
        hz += dz
    p.ajoute(V, F, UV, fin)
    f = Piece(); e = extrusion(Q, 0, 1, trous, fin_haut or fin)
    # faces du dessus et du dessous, reprises de l'extrusion des contours reduits
    n = len(Q) + sum(len(t) for t in trous); garde = [i for i, a in enumerate(e.f) if all(x < n for x in a)]
    V = e.v.copy(); V[:, 2] = z1
    f.v = V; f.f = [e.f[i] for i in garde]; f.uv = [e.uv[i] for i in garde]; f.m = [fin_haut or fin] * len(garde)
    g = Piece(); e2 = extrusion(B, 0, 1, trous, fin); garde = [i for i, a in enumerate(e2.f) if all(x >= n for x in a)]
    V = e2.v.copy(); V[:, 2] = z0; g.v = V; g.f = [e2.f[i] for i in garde]; g.uv = [e2.uv[i] for i in garde]; g.m = [fin] * len(garde)
    r = p + propre(f) + propre(g)
    for t in trous:
        t = [tuple(q) for q in (t if aire(t) < 0 else t[::-1])]; k = len(t); h = Piece(); F, UV = [], []; arc = 0.0
        for i in range(k):
            j = (i + 1) % k; l = math.dist(t[i], t[j]); F.append((i, j, k + j, k + i)); UV.append([(7000 + arc, z0), (7000 + arc + l, z0), (7000 + arc + l, z1), (7000 + arc, z1)]); arc += l
        r = r + h.ajoute([(x, y, z0) for x, y in t] + [(x, y, z1) for x, y in t], F, UV, fin)
    return r


def propre(p):
    """Retire les sommets inutilises."""
    u = sorted({i for f in p.f for i in f}); n = {a: b for b, a in enumerate(u)}; q = Piece()
    q.v = p.v[u]; q.f = [tuple(n[i] for i in f) for f in p.f]; q.uv = p.uv; q.m = p.m
    return q


# ------------------------------------------------------------------ trajectoires
def coude(points, R=1.0, pas=18):
    """Polyligne 3D dont chaque coin est arrondi au rayon R (ou une liste, un rayon par coin)."""
    P = [np.array(q, float) for q in points]; out = [P[0]]
    for i in range(1, len(P) - 1):
        a, b, c = P[i - 1], P[i], P[i + 1]; u, v = a - b, c - b; lu, lv = np.linalg.norm(u), np.linalg.norm(v); u /= lu; v /= lv; ang = math.acos(np.clip(u @ v, -1, 1))
        if ang > math.pi - .03:
            out.append(b); continue
        r = R[i - 1] if hasattr(R, "__len__") else R; d = min(r / math.tan(ang / 2), .48 * lu, .48 * lv); r = d * math.tan(ang / 2)
        o = b + norme(u + v) * r / math.sin(ang / 2); e0, e1 = (b + u * d - o) / r, (b + v * d - o) / r; tot = math.pi - ang; n = max(2, math.ceil(math.degrees(tot) / pas))
        out += [o + r * (math.sin(tot * (1 - k / n)) * e0 + math.sin(tot * k / n) * e1) / math.sin(tot) for k in range(n + 1)]
    out.append(P[-1])
    return np.array([q for k, q in enumerate(out) if k == 0 or np.linalg.norm(q - out[k - 1]) > 1e-4])


def souple(points, pas=.8):
    """Courbe lisse (Catmull-Rom centripete) passant par des points 3D."""
    P = np.array(points, float); P = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1:i + 3]; t = [0.0]
        for a, b in ((p0, p1), (p1, p2), (p2, p3)):
            t.append(t[-1] + max(np.linalg.norm(b - a), 1e-6) ** .5)
        n = max(2, math.ceil(np.linalg.norm(p2 - p1) / pas))
        for k in range(n):
            u = t[1] + (t[2] - t[1]) * k / n
            A1 = (t[1] - u) / (t[1] - t[0]) * p0 + (u - t[0]) / (t[1] - t[0]) * p1; A2 = (t[2] - u) / (t[2] - t[1]) * p1 + (u - t[1]) / (t[2] - t[1]) * p2; A3 = (t[3] - u) / (t[3] - t[2]) * p2 + (u - t[2]) / (t[3] - t[2]) * p3
            B1 = (t[2] - u) / (t[2] - t[0]) * A1 + (u - t[0]) / (t[2] - t[0]) * A2; B2 = (t[3] - u) / (t[3] - t[1]) * A2 + (u - t[1]) / (t[3] - t[1]) * A3
            out.append((t[2] - u) / (t[2] - t[1]) * B1 + (u - t[1]) / (t[2] - t[1]) * B2)
    out.append(P[-2])
    return np.array(out)


def allege(P, ang=7.0, lmax=6.0):
    """Retire les points superflus d'une polyligne la ou elle est presque droite."""
    P = np.asarray(P, float); garde = [0]; i = 0
    while i < len(P) - 1:
        j = i + 1
        while j < len(P) - 1 and np.linalg.norm(P[j + 1] - P[i]) < lmax:
            a, b = norme(P[i + 1] - P[i]), norme(P[j + 1] - P[j])
            if a @ b < math.cos(math.radians(ang)):
                break
            j += 1
        garde.append(j); i = j
    return P[garde]


def longueur(P):
    return np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]


def au_long(P, d):
    """Point et tangente a la distance d le long d'une polyligne (d < 0 : depuis la fin ; entre 0 et 1 avec 'f' : fraction)."""
    P = np.asarray(P, float); L = longueur(P); d = L[-1] + d if d < 0 else d; i = int(np.clip(np.searchsorted(L, d) - 1, 0, len(P) - 2)); t = (d - L[i]) / max(L[i + 1] - L[i], 1e-9)
    return P[i] + (P[i + 1] - P[i]) * t, norme(P[i + 1] - P[i])


def balaye(P, r, n=12, fin="inox", bouts=True, lg=11.0, aplat=None, ferme=False):
    """Tube le long de la polyligne P ; r : rayon ou un rayon par point ; aplat : (ax, ay, direction) pour une section ovale."""
    P = np.asarray(P, float); m = len(P); r = np.full(m, r) if np.isscalar(r) else np.asarray(r, float)
    T = np.zeros_like(P); d = np.diff(P, axis=0); d /= np.maximum(np.linalg.norm(d, axis=1), 1e-9)[:, None]
    T[0], T[-1] = d[0], d[-1]
    if m > 2:
        T[1:-1] = d[1:] + d[:-1]; T /= np.maximum(np.linalg.norm(T, axis=1), 1e-9)[:, None]
    x = np.array(aplat[2], float) if aplat else (np.array([0, 1.0, 0]) if abs(T[0][1]) < .9 else np.array([1.0, 0, 0])); x = norme(x - (x @ T[0]) * T[0])
    L = longueur(P); V, F, UV = [], [], []; ax, ay = aplat[:2] if aplat else (1, 1)
    for i in range(m):
        x = norme(x - (x @ T[i]) * T[i]); y = np.cross(T[i], x); k = 1.0
        if 0 < i < m - 1:
            k = 1 / max(.5, float(T[i] @ d[i]))                          # garde le diametre dans les coudes
        for j in range(n):
            a = 2 * math.pi * j / n; c, s_ = math.cos(a) * ax, math.sin(a) * ay
            V.append(P[i] + r[i] * (c * x + s_ * y))
    per = 2 * math.pi * float(r.max()); bloc_, deb = 0, 0.0
    for i in range(m - 1):
        if L[i + 1] - deb > lg and i:
            bloc_ += 1; deb = L[i]
        for j in range(n):
            k = (j + 1) % n; F.append((i * n + j, i * n + k, (i + 1) * n + k, (i + 1) * n + j)); u0, u1 = per * j / n + 100 * bloc_, per * (j + 1) / n + 100 * bloc_
            UV.append([(u0, L[i] - deb), (u1, L[i] - deb), (u1, L[i + 1] - deb), (u0, L[i + 1] - deb)])
    if bouts:
        for i, sens in ((0, -1), (m - 1, 1)):
            q = [i * n + j for j in range(n)]; q = q if sens > 0 else q[::-1]; F.append(tuple(q)); UV.append([(9000 + 50 * sens + r[i] * math.cos(2 * math.pi * (a % n) / n), r[i] * math.sin(2 * math.pi * (a % n) / n)) for a in q])
    return Piece().ajoute(np.array(V), F, UV, fin)


def tuyau(points, r, R=None, n=12, fin="inox", **k):
    return balaye(coude(points, R if R is not None else 3 * r), r, n, fin, **k)


def cable(points, r, n=8, fin="cable_blanc", pas=.9, **k):
    return balaye(souple(points, pas), r, n, fin, **k)


def annelee(points, r, anneau=.36, creux=.10, n=16, fin="gaine_noire", pas=.5):
    """Gaine souple annelee."""
    P = souple(points, pas); L = longueur(P); k = max(4, int(L[-1] / anneau)); d = np.linspace(0, L[-1], 3 * k + 1); Q = np.stack([np.interp(d, L, P[:, i]) for i in range(3)], 1)
    rr = np.where(np.arange(3 * k + 1) % 3 == 0, r - creux, r)
    return balaye(Q, rr, n, fin, lg=9.0)


def manchon(P, d0, d1, r, fin, n=14, ch=.03):
    """Bague ou ruban pose sur un tube entre les distances d0 et d1."""
    a, t = au_long(P, d0); b, _ = au_long(P, d1); l = np.linalg.norm(b - a)
    return revolution([(0, r * .9), (0, r - ch), (ch, r), (l - ch, r), (l, r - ch), (l, r * .9)], n, fin).T(repere(a, b - a))


# ------------------------------------------------------------------ petite quincaillerie
def ecrou(d=.25, h=None, tige_=.12, fin="visserie", rondelle=True, pans=6, n=10):
    """Ecrou ou tete de vis avec rondelle et bout de goujon, base en z = 0 ; d : diametre nominal."""
    h = h or .85 * d; e = .22 * d if rondelle else 0; rn, rw = .92 * d, 1.12 * d
    p = Piece()
    if rondelle:
        p = p + revolution([(0, rw), (e, rw), (e, rn * .8)], n, fin)
    p = p + revolution([(e, rn), (e + h - .12 * d, rn), (e + h, rn * .84), (e + h, .4 * d if tige_ else 0)], pans, fin, seuil=20)
    if tige_:
        p = p + revolution([(e + h - .01, .46 * d), (e + h + tige_, .44 * d), (e + h + tige_ + .05 * d, 0)], 7, fin)
    return p


def vis12(d=.25, fin="visserie", n=12):
    """Vis douze pans simplifiee avec collerette."""
    return revolution([(0, 1.15 * d), (.18 * d, 1.15 * d), (.30 * d, .98 * d), (.30 * d, .86 * d), (1.15 * d, .86 * d), (1.25 * d, .74 * d), (1.25 * d, .30 * d), (1.0 * d, .24 * d), (1.0 * d, 0)], n, fin, seuil=20)


def chc(d=.19, fin="visserie", n=12):
    """Vis a tete cylindrique, six pans creux."""
    return revolution([(0, 1.05 * d), (.02, 1.05 * d), (.02, .82 * d), (.92 * d, .82 * d), (d, .74 * d), (d, .40 * d), (.45 * d, .40 * d), (.45 * d, 0)], n, fin, seuil=20)


def bombee(d=.19, fin="visserie", n=12):
    """Vis a tete ronde avec empreinte."""
    return revolution([(0, 1.0 * d), (.20 * d, 1.0 * d), (.42 * d, .80 * d), (.55 * d, .42 * d), (.36 * d, .30 * d), (.36 * d, 0)], n, fin, seuil=50)


def couronne(piece, n, e, R, th0=0.0, vers="av", saute=(), tourne=0.0, th1=None):
    """Repete une piece n fois sur un cercle de l'axe moteur, axe Z local vers l'avant ou l'arriere."""
    pas = 360 / n if th1 is None else (th1 - th0) / max(n - 1, 1)
    return somme([piece.T(axial(e, R, th0 + pas * k, vers, tourne)) for k in range(n) if k not in saute])


def aux(piece, pts, z=0.0):
    """Repete une piece aux points (x, y) d'un plan local."""
    return somme([piece.T(tra(x, y, z)) for x, y in pts])


def connecteur(r=.5, l=1.5, fin="inox", boot=None, n=16, l_boot=.9, coude_=0.0):
    """Connecteur circulaire a bague moletee, axe Z ; boot : finition du manchon arriere."""
    p = revolution([(0, 0), (0, r * 1.02), (.10, r * 1.02), (.10, r * .88), (.18 * l, r * .88), (.18 * l, r * 1.10), (.22 * l, r * 1.14), (.55 * l, r * 1.14), (.58 * l, r * 1.06), (.58 * l, r * .92), (.86 * l, r * .92), (.90 * l, r * .80), (l, r * .78), (l, 0)], n, fin, seuil=30)
    if boot:
        p = p + revolution([(l - .05, r * .72), (l + .30 * l_boot, r * .74), (l + .55 * l_boot, r * .56), (l + l_boot, r * .50), (l + l_boot, 0)], n, boot, seuil=40)
    return p


def raccord(r, fin="inox", l=None, n=6):
    """Ecrou de raccord hydraulique avec sa manchette, axe Z, entree en z = 0."""
    l = l or 3.2 * r
    return revolution([(0, r * 1.02), (0, r * 1.62), (.02, r * 1.70), (.52 * l, r * 1.70), (.55 * l, r * 1.55), (.55 * l, r * 1.2)], n, fin, seuil=20) + revolution([(.5 * l, r * 1.35), (l - .04, r * 1.35), (l, r * 1.24), (l, r * .98)], 12, fin)


def collier(p, d, r, patte=(0, 1, 0), fin="silicone_bleu", acier="inox", l=.44, lp=.55, vis=True, ep=.10):
    """Collier coussine : bande de silicone, feuillard et patte de fixation orientee vers 'patte'."""
    M = repere(p, d, patte); n = 14
    q = revolution([(-l / 2, r * .97), (-l / 2, r + ep - .02), (-l / 2 + .02, r + ep), (l / 2 - .02, r + ep), (l / 2, r + ep - .02), (l / 2, r * .97)], n, fin, seuil=20) + revolution([(-l * .17, r + ep * .7), (-l * .17, r + ep + .035), (l * .17, r + ep + .035), (l * .17, r + ep * .7)], n, acier)
    q = q + extrusion(rect(lp + .10, .13, .02, r + ep + lp / 2 - .05), -l * .30, l * .30, fin=acier)
    if vis:
        q = q + ecrou(.17, tige_=.10).T(repere((r + ep + lp * .62, .065, 0), (0, 1, 0))) + revolution([(0, .15), (.10, .15), (.10, 0)], 6, acier).T(repere((r + ep + lp * .62, -.065, 0), (0, -1, 0)))
    return q.T(M)


def ligature(p, d, r, tete=(0, 1, 0), fin="nylon_bleu", l=.19, ep=.045):
    """Collier de serrage en nylon avec sa tete."""
    return (tube(-l / 2, l / 2, r * .985, r + ep, 14, fin, ch=.01) + boite((r - .01, r + .16), (-.13, .13), (-l * .75, l * .75), fin=fin, chanfrein=.03)).T(repere(p, d, tete))


def feuillard(p, d, r, l=.32, fin="inox", tete=(0, 1, 0), ep=.03):
    """Collier metallique a vis tangente."""
    return (tube(-l / 2, l / 2, r * .98, r + ep, 18, fin, ch=.008) + tige(-.34, .34, .11, 8, fin).T(repere((r + ep + .10, 0, 0), (0, 1, 0))) + boite((r - .01, r + ep + .12), (-.17, .17), (-l * .5, l * .5), fin=fin, chanfrein=.02)).T(repere(p, d, tete))


def collier_v(p, d, r, l=.62, tete=(0, 1, 0), fin="inox_poli"):
    """Collier en V : segments en V, bande plate percee repliee sur deux tourillons, vis en T filetee, ecrou long a touche de vernis rouge [V] (865, 873, 877, 906)."""
    R = r + .29; b = l * .36; e = .05; xb = R + .22; h = .25; k = .155; q = revolution([(-l / 2, r + .02), (-l / 2, r + .13), (-l * .40, r + .16), (-l * .27, R), (l * .27, R), (l * .40, r + .16), (l / 2, r + .13), (l / 2, r + .02)], 24, fin, seuil=25)
    al = math.atan2(h, xb) + math.acos((R + e - k) / math.hypot(xb, h)); n = 10
    for c in (1, -1):                                                                                                         # deux demi-bandes : arc, brin droit tangent, boucle autour du tourillon
        A = [((R + e) * math.cos(a), (R + e) * math.sin(a)) for a in np.linspace(math.pi, al, n)] + [(xb + k * math.cos(a), h + k * math.sin(a)) for a in np.linspace(al, al - 3.5, 5)] + [((R - .01) * math.cos(a), (R - .01) * math.sin(a)) for a in np.linspace(al - .10, math.pi, n - 2)]
        q = q + extrusion([(x, c * y) for x, y in (A if c < 0 else A[::-1])], -b, b, [], fin) + tube(-b - .035, b + .035, .045, .095, 8, fin).T(tra(xb, c * h, 0))
        for g in ((al + .22, al + .52) if c < 0 else (al + .24,)):                                                            # trous oblongs de la bande
            q = q + extrusion(enveloppe([(-.065, 0, .05), (.065, 0, .05)], 8), -.02, .003, [], "acier_sombre").T(repere(((R + e) * math.cos(g), c * (R + e) * math.sin(g), 0), (math.cos(g), c * math.sin(g), 0), (-math.sin(g), c * math.cos(g), 0)))
    v = tige(-.50, -.38, .105, 8, fin) + tige(-.40, 1.50, .06, 8, "acier_usine") + revolution([(.40, .07), (.40, .115), (.72, .115), (.74, .15), (.80, .15), (.82, .12)], 12, fin, seuil=30) + six_pans(.27, .12, fin=fin, z0=.80, deux_faces=True) + revolution([(.92, .115), (1.02, .108), (1.13, .066), (1.36, .064), (1.36, .05)], 10, "rouge_brique", seuil=40)
    return (q + v.T(repere((xb, 0, 0), (0, 1, 0)))).T(repere(p, d, tete))


def rotule(p, d, r, l=1.5, fin="inox_poli"):
    """Joint a rotule de conduite d'air : deux levres et une sphere."""
    return revolution([(-l / 2, r), (-l / 2, r + .10), (-l * .42, r + .16), (-l * .32, r + .16), (-l * .30, r + .30), (-l * .12, r + .42), (l * .10, r + .42), (l * .24, r + .32), (l * .26, r + .20), (l * .42, r + .20), (l / 2, r + .08), (l / 2, r)], 26, fin, seuil=50).T(repere(p, d))


def goupille(p, d, l=.5, fin="inox"):
    return tige(0, l, .05, 6, fin).T(repere(p, d))


# ------------------------------------------------------------------ faces cachees dans leur propre objet
def elague(o, rayons=20, eps=2e-4, portee=4.0):
    """Retire les faces qu'aucun rayon ne relie a l'exterieur de l'objet : bases de vis, recouvrements de volumes."""
    import bmesh
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    me = o.data; bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); t = BVHTree.FromBMesh(bm); i = np.arange(rayons) + .5; ph = math.pi * (1 + 5 ** .5) * i; u = i / rayons
    D = np.stack([np.sqrt(u) * np.cos(ph), np.sqrt(u) * np.sin(ph), np.sqrt(1 - u)], 1); mort = []
    for f in bm.faces:
        nn = np.array(f.normal); c = np.array(f.calc_center_median())
        if np.linalg.norm(nn) < .5:
            mort.append(f); continue
        x = norme(np.cross(nn, (0, 0, 1) if abs(nn[2]) < .9 else (1, 0, 0))); y = np.cross(nn, x); W = (D @ np.stack([x, y, nn])).tolist(); vu = False
        q = [np.array(v.co) for v in f.verts]; q = q if len(q) <= 8 else q[::len(q) // 8]
        for z in [c] + [c + .88 * (a - c) for a in q] + [c + .45 * (a - c) for a in q[::2]]:
            z = Vector(z + nn * eps * .25)
            if any(t.ray_cast(z, Vector(d), portee)[0] is None for d in W):
                vu = True; break
        if not vu:
            mort.append(f)
    n = len(mort)
    if n:
        bmesh.ops.delete(bm, geom=mort, context="FACES"); bm.to_mesh(me); me.update()
    bm.free()
    return n
