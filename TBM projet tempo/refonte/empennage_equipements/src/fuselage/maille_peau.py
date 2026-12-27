# -*- coding: utf-8 -*-
"""Maille reguliere des peaux du fuselage : une seule grille de quadrangles pour les neuf panneaux, du joint du capot au cone de queue.

  grille()                      -> (TH, A, SP) : angles et abscisses des noeuds (i : du toit au ventre, j : du nez vers la queue), cellules coupees en deux la ou la tole est tres courbe
  panneau(nom, tr, cote, ...)   -> objet Blender : quadrangles en rangs, couronne de rangs paralleles autour de chaque ouverture, bord des ouvertures exact, normales de la surface lisse
  plaque(nom, k, C, ...)        -> meme chose pour une plaque posee dans une ouverture (panneau visse de droite)
  surface(th, a, d)             -> point de la peau : surface_lisse partout, sauf a moins de 2,5 po de la porte du coffre, posee par son auteur sur surface_fuselage

Les rangs en travers passent par les joints longitudinaux du bas, les rangs en long par la couture du pare-brise et par les joints transversaux : deux panneaux voisins ont les memes noeuds.
Le dos de la tole n'existe qu'a 1,6 po (40 mm) des portes ; ailleurs personne ne le voit."""
import math
import numpy as np
import cotes_fuselage as F
import surface_fuselage as S
import surface_lisse as SL
import tolerie as T

PI = math.pi; BISEAU = .012; ANNEAU_DOS = 1.6; _G = {}
A_AILE = -232.3                                    # le karman et l'aile cachent la peau jusque-la : le joint bas du troncon de cabine, estime, y file droit


def _lis(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)


def theta_joint(tr, a):
    """angle (cote gauche) du joint longitudinal bas ; sous l'aile, celui du troncon de cabine reste a la hauteur qu'il a en sortant du karman."""
    P = np.array(F.JOINT_BAS[tr])[::-1]; a = np.asarray(a, float); b = np.minimum(a, A_AILE) if tr == "MI" else a; return S.theta_y(np.interp(b, P[:, 0], P[:, 1]), b, 1)


def grille():
    """noeuds de la grille commune. TH, A : (n, m) ; cles j_couture, j_mi, j_ar (rangs), i_AV, i_MI, i_AR (lignes des joints bas), SP (n - 1, m - 1) : 0, 1 ou 2, la cellule est coupee en travers en 1, 2 ou 4 selon la courbure et la largeur."""
    if _G: return _G
    sta = F.STATIONS; d = np.degrees; r = np.radians; tav, tmi, tar = (float(theta_joint(t, a)) for t, a in (("AV", sta["AV"][1]), ("MI", A_AILE), ("AR", sta["AR"][0])))
    P = [(0, 12, 4.0), (12, 48, 4.0), (48, 84, 4.5), (84, d(tar), 5.5), (d(tar), d(tav), 3.7), (d(tav), d(tmi), 4.0), (d(tmi), 180, 4.9)]; B = []
    for p, q, h in P: n = max(1, round((q - p) / h)); B += [p + (q - p) * i / n for i in range(n)]
    B = r(np.array(B + [180.0])); ix = {k: int(np.argmin(np.abs(B - t))) for k, t in (("AV", tav), ("MI", tmi), ("AR", tar))}; bosse = lambda k, l: np.clip(1 - np.abs(B - B[ix[k]]) / r(l), 0, 1)
    a0, a1, a2, a3 = sta["AV"][0], sta["AV"][1], sta["MI"][1], sta["AR"][1]; tip = float(S._verriere()[3][-1]); lin = lambda p, q, n: p + (q - p) * np.arange(1, n + 1) / n
    nz = np.arange(12) / 11; av = np.arange(1, 13) / 12; D = np.r_[lin(-118.0, -134.0, 7), lin(-134.0, -143.0, 6), lin(-143.0, a1, 9), lin(a1, a2, 32), lin(a2, a3, 29)]; ac = S.a_couture(np.minimum(B, tip)); ab = bord_avant(B) - BISEAU
    AA = np.concatenate([ab[:, None] + (ac - ab)[:, None] * nz, ac[:, None] + (-118.0 - ac)[:, None] * av, np.broadcast_to(D, (len(B), len(D)))], 1); AA[:, 11] = ac; jm, ja = 24 + 22 - 1, 24 + 22 + 32 - 1; assert abs(AA[0, jm] - a1) < 1e-9 and abs(AA[0, ja] - a2) < 1e-9
    TH = np.repeat(B[:, None], AA.shape[1], 1); f = lambda tr, a: np.asarray(theta_joint(tr, a), float); aj = AA[ix["AV"]].copy()
    TH[:, :jm + 1] += bosse("AV", 9)[:, None] * (f("AV", np.minimum(aj[:jm + 1], a0)) - tav); TH[:, jm + 1:] += bosse("MI", 16)[:, None] * (f("MI", np.maximum(aj[jm + 1:], a2)) - tmi); TH[:, ja + 1:] += np.where(B > B[ix["AR"]], bosse("AR", 180 - d(tar)), bosse("AR", 30))[:, None] * (f("AR", aj[ja + 1:]) - tar)
    TH[0], TH[-1] = 0.0, PI; ia = ix["AR"]; assert (ix["MI"] - ia) % 2 == 0 and (len(B) - 1 - ia) % 2 == 0; f_ = _lis((np.arange(AA.shape[1]) - (ja - 10)) / 10.0)
    for i in range(ia + 1, len(B) - 1, 2): TH[i] = (1 - f_) * TH[i] + f_ * (TH[i - 1] + TH[i + 1]) / 2      # le ventre du troncon arriere ne garde qu'une ligne sur deux : au joint, les autres tombent au milieu
    q = np.arange(5)[:, None, None] / 4; t4 = TH[None, :-1] * (1 - q) + TH[None, 1:] * q; a4 = AA[None, :-1] * (1 - q) + AA[None, 1:] * q; N = SL.normale(t4, a4); X = SL.point(t4, a4); w = np.degrees(np.arccos(np.clip((N[1:] * N[:-1]).sum(3), -1, 1))); l = np.linalg.norm(np.diff(X, axis=0), axis=3)
    pire = lambda x: np.maximum(x[..., 1:], x[..., :-1]); an = [pire(w.sum(0)), pire(np.maximum(w[0] + w[1], w[2] + w[3])), pire(w.max(0))]; la = [pire(l.sum(0)), pire(np.maximum(l[0] + l[1], l[2] + l[3])), pire(l.max(0))]; SP = np.zeros(la[0].shape, int); mini = np.where(np.arange(SP.shape[1]) >= ja, .78, .50)[None]
    for k in (0, 1): SP += (SP == k) & ((an[k] > 4.5) | (la[k] > 1.45)) & (la[k + 1] > mini)
    glisse = lambda Z, f: f([np.pad(Z, ((0, 0), (2, 2)), mode="edge")[:, d:d + Z.shape[1]] for d in range(5)], axis=0); SP = glisse(glisse(SP, np.max), np.min)      # pas de damier : une coupe va d'un seul tenant sur plusieurs rangs
    for i in range(ia, len(B) - 1, 2): SP[i:i + 2, ja - 6:ja] = SP[i:i + 2, ja - 6:ja].max(0)
    w2, l2 = np.concatenate([w[:, ia::2], w[:, ia + 1::2]]), np.concatenate([l[:, ia::2], l[:, ia + 1::2]]); an = [pire(w2.sum(0)), pire(np.maximum(w2[:4].sum(0), w2[4:].sum(0)))]; la = [pire(l2.sum(0)), pire(np.maximum(l2[:4].sum(0), l2[4:].sum(0))), pire(np.max([l2[j] + l2[j + 1] for j in (0, 2, 4, 6)], axis=0))]; SV = np.zeros(la[0].shape, int)
    for k in (0, 1): SV += (SV == k) & ((an[k] > 4.5) | (la[k] > 1.45)) & (la[k + 1] > .70)
    SV = glisse(glisse(SV, np.max), np.min)[:, ja:]
    _G.update(SPV=SV, TH=TH, A=AA, SP=SP, j_couture=11, j_mi=jm, j_ar=ja, i_AV=ix["AV"], i_MI=ix["MI"], i_AR=ix["AR"], tip=tip); return _G


def bord_avant(t):
    """abscisse a du bord avant de la peau aux angles t : le joint du capot recule de .039 po par pouce de hauteur au-dessus de y -6,4 (pieces_capot.sar), jeu de .063 po : la fente vue fait .12 po (N330KT, .11 a .12) [M]."""
    t = np.atleast_1d(np.asarray(t, float)); y = S.point(T.tour(t), np.full(len(t), F.A_JOINT), 0)[:, 1]; return -3.85 - np.maximum(69.40, 69.65 + .039 * y) - .063


# ------------------------------------------------------------------ surface
def _coffre():
    if "coffre" not in _G:
        import trous_fus_coffre as TC
        q, c = TC.trou_porte(); k = T.Carte(100.0); _G["coffre"] = (k, k.de_theta(np.stack([T.tour(q.theta(c[:, 0], c[:, 1])), c[:, 1]], 1)))
    return _G["coffre"]


def rayon(th, a):
    """surface lisse, ramenee sur S autour de la porte du coffre (0,6 mm au plus)."""
    th, a = np.broadcast_arrays(np.asarray(th, float), np.asarray(a, float)); t = T.tour(th); r = SL.rayon(t, a); q = (t > 1.15) & (t < 2.40) & (a > -95.5) & (a < -72.0)
    if q.any():
        k, c = _coffre(); p = k.de_theta(np.stack([t[q], a[q]], 1)); w = _lis(1 - T.distance(p, c) / 2.5); w = np.where(T.dedans(p, c), 1.0, w); r = np.array(r); r[q] += w * (S.rayon(t[q], a[q]) - r[q])
    return r


def surface(th, a, d=0.0):
    th, a = np.broadcast_arrays(np.asarray(th, float), np.asarray(a, float)); r = rayon(th, a); P = np.stack([r * np.sin(th), S.YC(a) + r * np.cos(th), a], -1); return P if np.ndim(d) == 0 and d == 0 else P + np.asarray(d)[..., None] * SL.normale(th, a)


# ------------------------------------------------------------------ outils du plan (u, a)
def _parite(P, A, B):
    """nombre impair de croisements d'un rayon horizontal avec les segments A-B : dedans."""
    out = np.zeros(len(P), bool)
    for k in range(0, len(P), 4000):
        p = P[k:k + 4000]; m = (A[:, 1][None] > p[:, 1:2]) != (B[:, 1][None] > p[:, 1:2]); dy = B[:, 1] - A[:, 1]; dy = np.where(np.abs(dy) < 1e-12, 1e-12, dy); x = A[:, 0] + (p[:, 1:2] - A[:, 1]) * (B[:, 0] - A[:, 0]) / dy; out[k:k + 4000] = (m & (p[:, :1] < x)).sum(1) % 2 == 1
    return out


def _dense(C, pas, ferme=True):
    """coupe les cotes plus longs que pas."""
    Q = np.r_[C, C[:1]] if ferme else C; L = []
    for p, q in zip(Q[:-1], Q[1:]): n = max(1, math.ceil(np.linalg.norm(q - p) / pas - 1e-6)); L += [p + (q - p) * i / n for i in range(n)]
    return np.array(L if ferme else L + [Q[-1]])


def _anneaux(C, dehors=1):
    """points de deux rangs paralleles au contour, du cote de la tole : le premier a le nombre de points du contour, le second un point sur deux environ ; un troisieme, plus large, autour des petits trous."""
    t = min(np.ptp(C[:, 0]), np.ptp(C[:, 1])); e1 = float(np.clip(.14 * t, .13, .36)); e2 = e1 + float(np.clip(.30 * t, .28, .74)); R = []; rg = [(e1, 0.0), (e2, .72 * (e2 - e1) + .25)]
    if t < 1.5 and dehors > 0: rg.append((e2 + .75, .95))
    for e, pas in rg:
        q = T.decale(C, dehors * e)
        if pas: l = T.longueur(q); n = max(6, round(l[-1] / max(pas, .45))); q = T.au_long(q, np.arange(n) * l[-1] / n)
        q = q[T.distance(q, C) > .93 * e]; g = []
        for p in q:                                # jamais deux points colles
            if all(np.hypot(*(p - z)) > .30 * e1 for z in g[-8:] + g[:2]): g.append(p)
        R.append(np.array(g).reshape(-1, 2))
    return np.concatenate(R), rg[-1][0]


def _soude(C, e=.03):
    """retire les points d'un contour serres a moins de e pouces : ils ne changent pas sa forme et donnaient des triangles en aiguille."""
    g = [C[0]]
    for p in C[1:]:
        if np.hypot(*(p - g[-1])) > e: g.append(p)
    if len(g) > 3 and np.hypot(*(g[-1] - g[0])) < e: g.pop()
    return np.array(g)


def _fermeture(f, b):
    """faces entre deux lignes de noeuds face a face : quadrangles si elles ont le meme nombre de points, sinon triangles en eventail court (rapport 2 ou 4)."""
    n, m = len(f) - 1, len(b) - 1
    if n == m: return [(f[t], f[t + 1], b[t + 1], b[t]) for t in range(n)]
    if m > n: return [q[::-1] for q in _fermeture(b, f)]
    r = n // m; L = []
    for s in range(m):
        z = f[s * r:(s + 1) * r + 1]; h = r // 2; L += [(z[t], z[t + 1], b[s]) for t in range(h)] + [(z[h], b[s + 1], b[s])] + [(z[t], z[t + 1], b[s + 1]) for t in range(h, r)]
    return L


def _cdt(P, E):
    from mathutils.geometry import delaunay_2d_cdt
    from mathutils import Vector
    r = delaunay_2d_cdt([Vector((float(x), float(y))) for x, y in P], [tuple(int(i) for i in e) for e in E], [], 0, 1e-7, True); ou = [q[0] if q else -1 for q in r[3]]; V = np.array([(v[0], v[1]) for v in r[0]]); return V, np.array([f for f in r[2]], int), ou


# ------------------------------------------------------------------ construction
def _bande_grille(tr, cote):
    """noeuds et coupes d'un panneau : TH, A (p, q), SP, et les noeuds du bord arriere quand ils ne sont pas ceux de la grille."""
    g = grille(); j0, j1 = {"AV": (0, g["j_mi"]), "MI": (g["j_mi"], g["j_ar"]), "AR": (g["j_ar"], g["A"].shape[1] - 1)}[tr]; i = g["i_" + tr]; TH, A, SP = g["TH"][:, j0:j1 + 1], g["A"][:, j0:j1 + 1], g["SP"][:, j0:j1]; ga, dr = g["SP"][:, j0 - 1] if j0 else None, g["SP"][:, j1].copy() if j1 < g["SP"].shape[1] else None; assert (np.diff(TH, axis=0) > 0).all()
    if tr == "MI": dr[g["i_AR"]:] = np.repeat(np.maximum(g["SPV"][:, 0] - 1, 0), 2)
    if tr == "AR" and cote == "V":                 # une ligne sur deux : le cone est etroit
        TH, A, SP, ga = TH[i::2], A[i::2], g["SPV"], ga[i::2] + 1; c = lambda M: np.concatenate([M, M[::-1]]); return np.concatenate([TH, 2 * PI - TH[:-1][::-1]]), np.concatenate([A, A[:-1][::-1]]), c(SP), c(ga), None
    if cote in "GD": s = 1 if cote == "G" else -1; return s * TH[:i + 1], A[:i + 1], SP[:i], None if ga is None else ga[:i], None if dr is None else dr[:i]
    c = lambda M: None if M is None else np.concatenate([M[i:], M[i:][::-1]]); return np.concatenate([TH[i:], 2 * PI - TH[i:-1][::-1]]), np.concatenate([A[i:], A[i:-1][::-1]]), c(SP), c(ga), c(dr)


def _assemble(k, th, a, SP, ga, dr, trous, domaine=None, encoche=None, arriere=None):
    """maille d'un domaine. th, a (n, m) noeuds ; trous : contours fermes (u, a) ; domaine : contour ferme (la tole est dedans) ; encoche : ligne ouverte (theta, a) entamant le bord avant ; arriere : angles des noeuds imposes au bord arriere.
    Rend les noeuds (theta, a), les faces (3 ou 4 indices), et pour chaque trou (puis le domaine) les indices de ses points."""
    n, m = th.shape; SP = SP.copy()
    if arriere is not None: SP[:, -1] = 0; dr = None
    X = [np.stack([th.ravel(), a.ravel()], 1)]; nid = np.arange(n * m).reshape(n, m); tot = n * m; bes = np.zeros((n - 1, m), int); bes[:, :-1] = SP; bes[:, 1:] = np.maximum(bes[:, 1:], SP)
    if ga is not None: bes[:, 0] = np.maximum(bes[:, 0], ga)
    if dr is not None: bes[:, -1] = np.maximum(bes[:, -1], dr)
    g = grille(); sous = {}; tm, am = [], []; ba, ta = a[:, 0] - (bord_avant(th[:, 0]) - BISEAU), np.abs(T.tour(th)); cou = (ta <= g["tip"] + 1e-9) & (np.abs(a - S.a_couture(np.minimum(ta, g["tip"]))) < 1e-9)
    for i, j in zip(*np.nonzero(bes)):              # noeuds intermediaires ; sur le bord du capot et sur la couture, ils suivent la ligne
        z = 2 ** bes[i, j]; t = th[i, j] + (th[i + 1, j] - th[i, j]) * np.arange(1, z) / z; b = a[i, j] + (a[i + 1, j] - a[i, j]) * np.arange(1, z) / z; sous[i, j] = list(range(tot, tot + z - 1)); tot += z - 1
        if j == 0 and abs(ba[i]) < 1e-9 and abs(ba[i + 1]) < 1e-9: b = bord_avant(t) - BISEAU
        elif cou[i, j] and cou[i + 1, j]: b = S.a_couture(np.minimum(np.abs(T.tour(t)), g["tip"]))
        tm.append(t); am.append(b)
    if tm: X.append(np.stack([np.concatenate(tm), np.concatenate(am)], 1))
    rang = lambda i, j: [int(nid[i, j])] + sous.get((i, j), []) + [int(nid[i + 1, j])]; XY = np.concatenate(X); UA = k.de_theta(np.stack([XY[:, 0], XY[:, 1]], 1))
    lim = np.zeros(tot, bool); lim[nid[0]] = lim[nid[-1]] = lim[nid[:, 0]] = lim[nid[:, -1]] = True; lim[[x for (p, q), z in sous.items() if q in (0, m - 1) for x in z]] = True      # bord du panneau : ses noeuds restent
    bon = np.ones(tot, bool); PT, ED, cont = [], [], []; C2 = list(trous) + ([domaine] if domaine is not None else []); rmax = []
    for q, C in enumerate(C2):
        dom = domaine is not None and q == len(C2) - 1; R, e = _anneaux(C, -1 if dom else 1); ins = T.dedans(UA, C); d = T.distance(UA, C); bon &= (ins if dom else ~ins) & (d > np.where(lim & (not dom), .15, e + .42)); rmax.append(e); cont.append(np.arange(len(C)) + tot); PT.append(C); tot += len(C); o = cont[-1]; ED.append(np.stack([o, np.roll(o, -1)], 1)); PT.append(R); tot += len(R)
    if encoche is not None:
        E = k.de_theta(encoche); poly = np.r_[E, [[E[-1, 0], E[-1, 1] + 9], [E[0, 0], E[0, 1] + 9]]]; RE = T.decale(E, .40, False); RE = RE if not T.dedans(RE, poly).any() else T.decale(E, -.40, False); RE = T.au_long(RE, np.linspace(0, T.longueur(RE, False)[-1], max(3, round(T.longueur(RE, False)[-1] / 1.0)))[1:-1], False); bon &= ~T.dedans(UA, poly) & (T.distance(UA, E, False) > np.where(lim, .30, 1.0)); o = np.arange(len(E)) + tot; ED.append(np.stack([o[:-1], o[1:]], 1)); PT.append(E); tot += len(E); cont.append(o); iE = tot; PT.append(RE); tot += len(RE)
    # cellules : gardees quand leurs coins sont tous bons et qu'aucun point de contour n'y tombe
    ii, jj = np.meshgrid(np.arange(n - 1), np.arange(m - 1), indexing="ij"); co = np.stack([nid[ii, jj], nid[ii + 1, jj], nid[ii + 1, jj + 1], nid[ii, jj + 1]], -1); cel = bon[co].all(-1)
    cen = UA[co].mean(2).reshape(-1, 2)
    for q, C in enumerate(C2):
        dom = domaine is not None and q == len(C2) - 1; ins = T.dedans(cen, C); cel &= ((ins if dom else ~ins) & (T.distance(cen, C) > rmax[q] + .30)).reshape(cel.shape)
    if encoche is not None: cel &= (~T.dedans(cen, poly) & (T.distance(cen, E, False) > .70)).reshape(cel.shape)
    if arriere is not None: cel[:, -1] = False
    Fq = []
    for p, q in zip(*np.nonzero(cel)):
        Fq += _fermeture(rang(p, q), rang(p, q + 1))
    # zone restante : bord des cellules retirees
    ar = {}
    def arete(p, q): c = (min(p, q), max(p, q)); ar[c] = ar.get(c, 0) + 1
    for p, q in zip(*np.nonzero(~cel)):
        for r in (q, q + 1):
            if arriere is not None and r == m - 1: continue
            z = rang(p, r)
            for x, y in zip(z[:-1], z[1:]): arete(x, y)
        arete(int(co[p, q, 1]), int(co[p, q, 2])); arete(int(co[p, q, 0]), int(co[p, q, 3]))
    bo = [c for c, v in ar.items() if v == 1]; ARR = None
    if arriere is not None:
        o = [int(nid[0, -1])] + list(range(tot, tot + len(arriere) - 2)) + [int(nid[-1, -1])]; q = np.stack([arriere[1:-1], np.full(len(arriere) - 2, a[0, -1])], 1); PT.append(k.de_theta(q)); ARR = q; tot += len(q); bo += list(zip(o[:-1], o[1:]))
    if tot == len(UA): UA2 = UA
    else: UA2 = np.concatenate([UA] + PT)
    if encoche is not None:                        # le premier et le dernier point de l'encoche coupent le bord avant
        for z in (cont[-1][0], cont[-1][-1]):
            for c in list(bo):
                p, q = UA2[c[0]], UA2[c[1]]; w = UA2[z]; l = np.linalg.norm(q - p); s = float((w - p) @ (q - p)) / l ** 2
                if 0 < s < 1 and np.linalg.norm(p + s * (q - p) - w) < 2e-3: bo.remove(c); bo += [(c[0], z), (z, c[1])]; break
    E1 = np.array(bo, int).reshape(-1, 2)
    if len(E1):
        libre = np.zeros(tot, bool); libre[E1.ravel()] = True; libre[len(UA):] = True; pres = np.zeros(len(UA), bool)
        for p, q in zip(*np.nonzero(~cel)):
            for x in rang(p, q) + rang(p, q + 1):
                if bon[x]: pres[x] = True
        if arriere is not None: pres[nid[1:-1, -1]] = False
        libre[:len(UA)] |= pres; I = np.nonzero(libre)[0]; ren = np.full(tot, -1); ren[I] = np.arange(len(I)); dedans = _parite(UA2[I], UA2[E1[:, 0]], UA2[E1[:, 1]]); gar = np.ones(len(I), bool); anneau = np.zeros(tot, bool); o = len(UA)
        for q, C in enumerate(C2): anneau[cont[q][-1] + 1:cont[q][-1] + 1 + len(PT[2 * q + 1])] = True
        if encoche is not None: anneau[iE:iE + len(RE)] = True
        ra = anneau[I]; d1 = np.full(len(I), 9.0)
        if ra.any():
            P1 = UA2[I[ra]]; gar[ra] = dedans[ra]; Q = UA2[E1]; seg = Q[:, 1] - Q[:, 0]; l2 = (seg ** 2).sum(1) + 1e-12; t = np.clip(((P1[:, None] - Q[None, :, 0]) * seg).sum(2) / l2, 0, 1); d = np.linalg.norm(P1[:, None] - Q[None, :, 0] - t[..., None] * seg, axis=2).min(1); z = np.nonzero(ra)[0]; gar[z[d < .30]] = False
            for q, C in enumerate(C2):             # un rang ne mord pas sur le contour voisin
                own = np.zeros(tot, bool); own[cont[q][-1] + 1:cont[q][-1] + 1 + len(PT[2 * q + 1])] = True; o_ = own[I]
                for r, D in enumerate(C2):
                    if r != q and o_.any(): z = np.nonzero(o_)[0]; gar[z[(T.distance(UA2[I[z]], D) < .30) | (T.dedans(UA2[I[z]], D) if not (domaine is not None and r == len(C2) - 1) else False)]] = False
        I = I[gar]; ren[:] = -1; ren[I] = np.arange(len(I)); EE = np.concatenate([E1] + ED); EE = EE[(ren[EE] >= 0).all(1)]; V, TR, ou = _cdt(UA2[I], ren[EE]); assert all(q >= 0 for q in ou), "point ajoute par la triangulation"
        c = V[TR].mean(1); g_ = _parite(c, UA2[E1[:, 0]], UA2[E1[:, 1]])
        for q, C in enumerate(C2): z = T.dedans(c, C); g_ &= z if (domaine is not None and q == len(C2) - 1) else ~z
        if encoche is not None: g_ &= ~T.dedans(c, poly)
        W = I[np.array(ou)]; TR = W[TR[g_]]; ar2 = np.abs(np.cross(UA2[TR[:, 1]] - UA2[TR[:, 0]], UA2[TR[:, 2]] - UA2[TR[:, 0]])); assert len(ar2) and ar2.min() > 1e-5, "triangle plat"; Fq += [tuple(t) for t in TR]
    TA = np.concatenate([XY] + [np.stack([np.zeros(len(p)), np.zeros(len(p))], 1) for p in PT]) if len(PT) else XY
    for q, p in enumerate(PT): pass
    o = len(XY)
    for p in PT: TA[o:o + len(p)] = np.stack([T.tour(k.theta(p[:, 0], p[:, 1])), p[:, 1]], 1); o += len(p)
    if encoche is not None: TA[cont[-1]] = np.stack([encoche[:, 0], encoche[:, 1]], 1)
    if ARR is not None: TA[len(TA) - len(ARR):] = ARR
    # sens : la normale (u, a) vers le dehors
    Fq = [tuple(int(x) for x in f) for f in Fq]; P2 = UA2; Fs = []
    for f in Fq:
        p = P2[list(f)]; s = float(sum(p[x][0] * p[(x + 1) % len(f)][1] - p[(x + 1) % len(f)][0] * p[x][1] for x in range(len(f)))); Fs.append(f if s > 0 else f[::-1])
    return TA, P2, Fs, cont, nid, rang


def _objet(nom, k, TA, UA, Fq, bords, fin, fin_dos, dos, ep, G=None):
    """faces, puis chant de chaque bord (indices de points, contour exact, dos ou non). bords : [(ids, contour exact (u, a), garder le dos, ferme)]."""
    us = np.unique(np.concatenate([np.array(f) for f in Fq])); ren = np.full(len(TA), -1); ren[us] = np.arange(len(us)); th, a = TA[us, 0], TA[us, 1]; V = [surface(th, a) if G is None else surface(th + G[us, 0], a + G[us, 1])]; N0 = SL.normale(th, a); g = grille(); t_ = np.abs(T.tour(th)); cr = (t_ <= g["tip"] + 1e-9) & (np.abs(a - S.a_couture(np.minimum(t_, g["tip"]))) < 1e-6); NP, NM = (N0.copy(), N0.copy())
    if cr.any(): NP[cr] = SL.normale(th[cr], a[cr], cote=np.ones(cr.sum())); NM[cr] = SL.normale(th[cr], a[cr], cote=-np.ones(cr.sum()))
    FA, NN, UV, M = [], [], [], []; sens = 1
    f0 = ren[list(Fq[0])]; q = V[0][f0]; sens = 1 if np.dot(np.cross(q[1] - q[0], q[2] - q[0]), N0[f0[0]]) > 0 else -1
    for f in Fq:
        r = ren[list(f)][::sens]; am, tm = a[r].mean(), np.abs(t_[r]).mean(); nez = am > float(S.a_couture(min(tm, g["tip"]))) if cr[r].any() else True; FA.append(tuple(r)); NN.append((NP if nez else NM)[r]); UV.append(UA[us[r]]); M.append(fin)
    n = len(us); dec = 0
    for ids, C, garde, ferme in bords:
        # le contour est parcouru avec la tole a gauche ou a droite : on prend la direction du chant dans la tole
        K = len(C); t = T.tour(k.theta(C[:, 0], C[:, 1])); Ne = SL.normale(t, C[:, 1]); Xe = surface(t, C[:, 1]); Xi = V[0][ren[ids]]; D = Xe - Xi; D -= (D * Ne).sum(1, keepdims=True) * Ne; l = np.linalg.norm(D, axis=1, keepdims=True); D = D / np.maximum(l, 1e-9)
        i0, i1 = n, n + K; V += [Xe - BISEAU * Ne, Xe - ep * Ne]; n += 2 * K; L = T.longueur(C, ferme); dl = np.floor(L[:-1] / 90.0) * 500.0; e = 6000 + dec * 700; dec += 1; idx = ren[ids]
        rg = [(idx, N0[idx], np.arange(K) + i0, D, 0.0, BISEAU), (np.arange(K) + i0, D, np.arange(K) + i1, D, BISEAU, ep)]; fi = [fin, fin]
        if garde:
            de = T.decale(C, ANNEAU_DOS if garde > 0 else -ANNEAU_DOS, ferme); td = T.tour(k.theta(de[:, 0], de[:, 1])); V.append(surface(td, de[:, 1]) - ep * SL.normale(td, de[:, 1])); rg.append((np.arange(K) + i1, -Ne, np.arange(K) + n, -Ne, None, None)); fi.append(fin_dos); n += K
        tri = None
        for (P_, NA, Q_, NB, h0, h1), fx in zip(rg, fi):
            for i in range(K if ferme else K - 1):
                j = (i + 1) % K; f = (P_[i], Q_[i], Q_[j], P_[j]); no = (NA[i], NB[i], NB[j], NA[j]); L1 = L[i + 1]
                if h0 is None: c = C[i] * (-1, 1) + (2000, 0); c2 = C[j] * (-1, 1) + (2000, 0); g1 = de[i] * (-1, 1) + (2000, 0); g2 = de[j] * (-1, 1) + (2000, 0); u = (c, g1, g2, c2)
                else: o = e + dl[i]; u = ((o + L[i], -h0), (o + L[i], -h1), (o + L1, -h1), (o + L1, -h0))
                W = np.concatenate(V) if tri is None else tri; tri = W; q = W[list(f)]; s = np.dot(np.cross(q[1] - q[0], q[2] - q[0]) + np.cross(q[2] - q[0], q[3] - q[0]), no[0] + no[1] + no[2] + no[3])
                if s < 0: f, no, u = f[::-1], no[::-1], u[::-1]
                FA.append(tuple(int(x) for x in f)); NN.append(np.array(no)); UV.append(np.array(u, float)); M.append(fx)
    o = T._objet(nom, np.concatenate(V), FA, np.concatenate(NN), np.concatenate(UV), M); o["ouvert"] = 1; return o


def panneau(nom, tr, cote, trous, fin="fuselage_ext", fin_dos="primaire_vert", dos=(), encoche=None, arriere=None, ep=F.EP_PEAU):
    """trous : [(nom, contour (theta, a))] ; dos : noms des ouvertures dont le dos de la tole se voit ; encoche : ligne ouverte (theta, a) du puits du train ; arriere : angles imposes au bord arriere (cone de queue)."""
    k = T.Carte({"G": 80.0, "D": -80.0, "V": 180.0}[cote]); th, a, SP, ga, dr = _bande_grille(tr, cote); H = [T.direct(_dense(_soude(k.de_theta(c)), 1.2)) for _, c in trous]; HB = [T.decale(h, BISEAU) for h in H]; TA, UA, Fq, cont, nid, rang = _assemble(k, th, a, SP, ga, dr, HB, encoche=encoche, arriere=arriere)
    B = [(cont[i], H[i], 1 if any(trous[i][0].startswith(d) for d in dos) else 0, True) for i in range(len(H))]
    if tr == "AV":                                 # chant du bord avant, vu capot ouvert
        L = [int(nid[0, 0])] + [x for i in range(nid.shape[0] - 1) for x in rang(i, 0)[1:]]
        us = {x for f in Fq for x in f}; S_ = [[]]
        for x in L:
            if x in us: S_[-1].append(x)
            elif S_[-1]: S_.append([])
        for s in S_:
            if len(s) > 1: B.append((np.array(s), UA[s] + (0, BISEAU), 0, False))
    G = np.zeros((len(TA), 2)); r = .003 / 25.0     # recouvrement de .003 po avec les panneaux voisins : aucune fente a la jonction
    s = -1 if cote == "D" else 1; G[nid[0], 0] -= s * r; G[nid[-1], 0] += s * r
    if tr != "AV": G[[x for i in range(nid.shape[0] - 1) for x in rang(i, 0)], 1] = .003
    if tr != "AR": G[[x for i in range(nid.shape[0] - 1) for x in rang(i, nid.shape[1] - 1)], 1] = -.003
    return _objet(nom, k, TA, UA, Fq, B, fin, fin_dos, dos, ep, G)


def plaque(nom, k, C, tr="AV", cote="D", fin="fuselage_ext", fin_dos="primaire_vert", ep=.055, dos=True):
    """tole posee dans une ouverture (panneau visse) : memes rangs que la peau autour, contour exact, bord arrondi. C : contour ferme (u, a) dans la carte k."""
    _, a, _, _, _ = _bande_grille(tr, cote); q = np.nonzero((a.max(0) > C[:, 1].min() - 4) & (a.min(0) < C[:, 1].max() + 4))[0]; s = slice(q[0], q[-1] + 1); th, a, SP, ga, dr = _bande_grille(tr, cote); H = T.direct(_dense(C, 1.2)); TA, UA, Fq, cont, nid, rang = _assemble(k, th[:, s], a[:, s], SP[:, s.start:s.stop - 1], None, None, [], domaine=T.decale(H, -BISEAU))
    return _objet(nom, k, TA, UA, Fq, [(cont[0], H, -1 if dos else 0, True)], fin, fin_dos, dos, ep)
