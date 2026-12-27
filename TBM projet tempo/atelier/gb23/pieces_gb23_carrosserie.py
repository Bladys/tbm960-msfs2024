# -*- coding: utf-8 -*-
"""Carrosserie du groupe de parc Guinault GB2/3 : capot qui s'ouvre (tôle pliée, joint, mousses, raidisseurs, charnières, vérin à gaz, grenouillères), grand bac arrière, bac gauche à persiennes.

Longueurs en MILLIMÈTRES dans les fonctions, dans l'ordre (x gauche, h hauteur, a avant) ; converties en pouces à la sortie. Cotes communes : cotes_gb23 (G) ; mécanismes : mouv_gb23_carrosserie (K).
Les tôles sont des polyèdres à plis arrondis et d'épaisseur constante (classe Plie) : normales exactes, coque fermée, une île d'UV par face, chaque pli déroulé dans le prolongement d'une de ses faces."""
import math
import numpy as np
import cotes_gb23 as G
import mouv_gb23_carrosserie as K
import tolerie as T
from geo import Piece, somme, objet, jette, revolution, IN
from formes import repere, balaye, coude, bloc, adouci

m = 1 / 25.4
JAUNE, DEDANS, ZINC, NOIR, GOMME, ALU, SOMBRE = "gb_jaune", "gb_jaune_int", "gb_zingue", "noir_satin", "caoutchouc_noir", "isolant_alu", "interieur_noir"
MIR = np.diag([-1.0, 1, 1, 1])
# repères des profils extrudés : (u, v) du contour et direction z de l'extrusion, écrits dans (x, h, a)
R_A = np.eye(4); R_X = np.array([[0, 0, 1, 0], [0, 1, 0, 0], [1, 0, 0, 0], [0, 0, 0, 1.0]]); R_H = np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, 1, 0, 0], [0, 0, 0, 1.0]])      # R_A : contour (x, h) le long de a ; R_X : contour (a, h) le long de x ; R_H : contour (x, a) le long de h


# ================================================================== outils
def V3(*q): return np.array(q, float)
def unit(v): return np.asarray(v, float) / np.linalg.norm(v)
def bl(C, z0, z1, c=.6, fin=ZINC, M=R_A, bas=None, trous=(), haut=None): return bloc([(x * m, y * m) for x, y in C], z0 * m, z1 * m, c * m, fin, (c if bas is None else bas) * m, [[(x * m, y * m) for x, y in t] for t in trous], haut).T(M)
def rv(P, n, fin, o, z, **k): return revolution([(a * m, r * m) for a, r in P], n, fin, **k).T(repere(np.asarray(o, float) * m, z))      # révolution [(z, r)] posée en o le long de z
def rond(P, r, pas=30.0): return adouci([tuple(q) for q in P], r, pas)
def carre(x0, x1, y0, y1, r=0.0, pas=30.0): return rond([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], r, pas)


def fusion(L):
    """réunit des objets et des Pieces en un seul objet, avec leurs normales"""
    V, F, N, UV, M = [], [], [], [], []; o0 = 0
    for i, x in enumerate(L):
        o = x if hasattr(x, "data") else objet(x, "tmp"); me = o.data; n = len(me.vertices); co = np.empty(3 * n); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3) / IN; cn = np.empty(3 * len(me.loops)); me.corner_normals.foreach_get("vector", cn); cn = cn.reshape(-1, 3); uv = np.empty(2 * len(me.loops)); me.uv_layers.active.data.foreach_get("uv", uv)
        V.append(np.stack([co[:, 0], co[:, 2], -co[:, 1]], 1)); N.append(np.stack([cn[:, 0], cn[:, 2], -cn[:, 1]], 1)); UV.append(uv.reshape(-1, 2)); fi = [q.name for q in me.materials]
        for p in me.polygons: F.append(tuple(int(j) + o0 for j in p.vertices)); M.append(fi[p.material_index])
        o0 += n; jette(o)
    return T._objet("x", np.concatenate(V), F, np.concatenate(N), np.concatenate(UV), M)


class Plie:
    """Tôle pliée : faces planes vues de l'EXTÉRIEUR, épaisseur ep vers l'intérieur, plis arrondis (rayon extérieur R ; rc pour un pli rentrant), raccords arrondis aux sommets.
    S : sommets {nom: (x, h, a)} en mm. face(nom, sommets, dehors) : le sens de parcours est retrouvé avec dehors ; une arête commune à deux faces devient un pli ; trous : contours (u, v) en mm dans le repère de la face."""

    def __init__(s, S, ep=1.5, R=3.0, rc=1.2, fin=JAUNE, dedans=DEDANS): s.S = {k: np.asarray(v, float) for k, v in S.items()}; s.ep, s.R, s.rc, s.fin, s.dedans, s.F = ep, R, rc, fin, dedans, []

    def face(s, nom, sommets, dehors, o=None, trous=()):
        c = sommets.split() if isinstance(sommets, str) else list(sommets); P = np.array([s.S[k] for k in c]); Q = np.roll(P, -1, 0); n = unit(np.cross(P, Q).sum(0))
        if n @ np.asarray(dehors, float) < 0: c, n = c[::-1], -n
        assert np.abs((P - P.mean(0)) @ n).max() < .06, (nom, "face gauche", np.abs((P - P.mean(0)) @ n).max())
        u = np.cross((0, 1.0, 0), n); u = unit(u) if np.linalg.norm(u) > .05 else V3(1, 0, 0); f = dict(nom=nom, c=c, n=n, u=u, v=np.cross(n, u), o=np.asarray(P[0] if o is None else o, float), trous=list(trous)); s.F.append(f); return f

    @staticmethod
    def plat(f, X): X = np.asarray(X, float) - f["o"]; return np.stack([X @ f["u"], X @ f["v"]], -1)

    @staticmethod
    def esp(f, P): P = np.asarray(P, float); return f["o"] + P[..., :1] * f["u"] + P[..., 1:2] * f["v"]

    def objet(s):
        V, N = [], []; F, NC, UV, M = [], [], [], []; iu = [0]

        def pose(p, n): V.append(np.asarray(p, float)); N.append(unit(n)); return len(V) - 1

        def ajoute(f, uv, fin=None): F.append(tuple(int(i) for i in f)); NC.append([N[i] for i in f]); UV.append([(float(a) * m, float(b) * m) for a, b in uv]); M.append(fin or s.fin)
        E = {(f["c"][k], f["c"][(k + 1) % len(f["c"])]): (i, k) for i, f in enumerate(s.F) for k in range(len(f["c"]))}; pli = {}
        for f in s.F: f["p"] = s.plat(f, np.array([s.S[k] for k in f["c"]])); f["d"] = [0.0] * len(f["c"])
        for (a, b), (i, k) in E.items():
            if (b, a) not in E or (b, a) in pli: continue
            j, l = E[(b, a)]; f, g = s.F[i], s.F[j]; e = unit(s.S[b] - s.S[a]); th = math.acos(np.clip(f["n"] @ g["n"], -1, 1)); sg = 1 if np.cross(g["n"], -e) @ f["n"] < 0 else -1; r = s.R if sg > 0 else s.rc
            if th < .01: continue
            f["d"][k] = g["d"][l] = r * math.tan(th / 2); pli[(a, b)] = (i, k, j, l, e, th, sg, r)
        for f in s.F:                                                          # contour de chaque face, reculé de la largeur de ses plis
            q = f["p"]; f["q"] = []; n = len(q)
            for k in range(n):
                e0, e1 = unit(q[k] - q[k - 1]), unit(q[(k + 1) % n] - q[k]); A = np.array([(-e0[1], e0[0]), (-e1[1], e1[0])]); d = np.array([f["d"][k - 1], f["d"][k]]); z = q[k] + (np.linalg.solve(A, d) if abs(np.linalg.det(A)) > 1e-4 else A[0] * d.max()); f["q"].append(pose(s.esp(f, z), f["n"]))
            f["x"] = np.array([s.plat(f, V[i]) for i in f["q"]])
        dec = lambda: iu.__setitem__(0, iu[0] + 1) or iu[0] * 1500.0            # décalage propre à chaque île
        for f in s.F:
            f["dec"] = dec(); C = f["x"] * m; H = [np.asarray(t, float) for t in f["trous"]]; ids = list(f["q"]); P, tr, bo, _ = T.triangule(C, [h * m for h in H], (90.0, 90.0)); vers = dict(zip(bo[0], ids))
            for h, b in zip(H, bo[1:]):
                h = T.direct(h)[::-1]; vers.update(zip(b, [pose(s.esp(f, z), f["n"]) for z in h]))
            for t in tr: ajoute([vers[i] for i in t], [P[i] / m + (f["dec"], 0) for i in t])
        bord = {}
        for (a, b), (i, k, j, l, e, th, sg, r) in pli.items():
            f, g = s.F[i], s.F[j]; bis = unit(f["n"] + g["n"]); kk = 1 if th < .75 else 2; arcs = []; pr = f if len(f["trous"]) or np.linalg.norm(np.ptp(f["p"], 0)) >= np.linalg.norm(np.ptp(g["p"], 0)) else g; x0, x1 = s.plat(pr, s.S[a]), s.plat(pr, s.S[b]); ee = unit(x1 - x0); ni = np.array([-ee[1], ee[0]]) * (1 if pr is f else -1); d = f["d"][k]
            for bout, kf, kg in ((a, k, (l + 1) % len(g["c"])), (b, (k + 1) % len(f["c"]), l)):
                o = s.S[bout]; i0, i1 = f["q"][kf], g["q"][kg]; s0, s1 = (V[i0] - s.S[a]) @ e, (V[i1] - s.S[a]) @ e; L = [(i0, s0)]
                for z in range(1, kk):
                    t = z / kk; n = (math.sin((1 - t) * th) * f["n"] + math.sin(t * th) * g["n"]) / math.sin(th); q = s0 + (s1 - s0) * t; L.append((pose(s.S[a] + e * q - sg * bis * r / math.cos(th / 2) + sg * r * n, n), q))
                arcs.append(L + [(i1, s1)])
            A, B_ = arcs
            def uv(L, z): t = (z if pr is f else kk - z) / kk; return x0 + ee * L[z][1] + ni * (d - r * th * t) + (pr["dec"], 0)
            for z in range(kk): ajoute([B_[z][0], A[z][0], A[z + 1][0], B_[z + 1][0]], [uv(B_, z), uv(A, z), uv(A, z + 1), uv(B_, z + 1)]); bord.setdefault(a, {})[A[z + 1][0]] = A[z][0]; bord.setdefault(b, {})[B_[z][0]] = B_[z + 1][0]
        for som, D in bord.items():                                             # raccords aux sommets où toutes les arêtes sont pliées
            z0 = next(iter(D)); L = [z0]; z = D[z0]
            while z != z0 and z in D and len(L) < 40: L.append(z); z = D[z]
            if z != z0 or len(L) < 3 or len(L) != len(D): continue
            n = unit(sum(N[i] for i in L)); c = np.mean([V[i] for i in L], 0); ry = np.mean([np.linalg.norm(V[i] - c) for i in L]); h = np.mean([(1 - N[i] @ n) for i in L]) * s.R; x = unit(np.cross(n, (1.0, 0, 0) if abs(n[0]) < .8 else (0, 1.0, 0))); y = np.cross(n, x); o = dec(); w = lambda i: ((V[i] - c) @ x + o, (V[i] - c) @ y)
            if len(L) == 3: ajoute(L, [w(i) for i in L]); continue
            ic = pose(c + n * h, n)
            for i in range(len(L)): ajoute([L[i], L[(i + 1) % len(L)], ic], [w(L[i]), w(L[(i + 1) % len(L)]), w(ic)])
        n = len(V); ne = len(F)                                                 # dos de la tôle, puis chants
        V += [V[i] - s.ep * N[i] for i in range(n)]; N += [-N[i] for i in range(n)]
        for t in range(ne): f = F[t][::-1]; ajoute([i + n for i in f], [(-a / m + 7e5, b / m) for a, b in UV[t][::-1]], s.dedans)
        dir_ = {(f[k], f[(k + 1) % len(f)]) for f in F[:ne] for k in range(len(f))}; suite = {a: b for a, b in dir_ if (b, a) not in dir_}; W = {a: unit(np.cross(V[b] - V[a], N[a] + N[b])) for a, b in suite.items()}; avant = {b: a for a, b in suite.items()}; reste = set(suite)
        while reste:
            a = min(reste); arc = 0.0; o = dec()
            while a in reste:
                reste.discard(a); b = suite[a]; l = np.linalg.norm(V[b] - V[a]); w = W[a]; wa, wb = (unit(w + W[z]) if z in W and W[z] @ w > .72 else w for z in (avant[a], b))
                F.append((b, a, a + n, b + n)); NC.append([wb, wa, wa, wb]); UV.append([((o + arc + l) * m, 0), ((o + arc) * m, 0), ((o + arc) * m, s.ep * m), ((o + arc + l) * m, s.ep * m)]); M.append(s.fin); arc += l; a = b
        return T._objet("x", np.array(V) * m, F, np.array([q for f in NC for q in f]), np.array([q for f in UV for q in f]), M)


# ------------------------------------------------------------------ visserie
def _pont(A, B_, F, U, V):
    """bande de triangles entre deux anneaux d'indices A (dehors) et B_ (dedans), de tailles différentes"""
    an = lambda L: np.unwrap([math.atan2(V[i][1], V[i][0]) for i in L]); i = j = 0; a, b = an(A), an(B_); a, b = np.r_[a, a[0] + 2 * math.pi], np.r_[b, b[0] + 2 * math.pi]; na, nb = len(A), len(B_)
    while i < na or j < nb:
        if j >= nb or (i < na and a[i + 1] <= b[j + 1] + 1e-9): t = (A[i], A[(i + 1) % na], B_[j % nb]); i += 1
        else: t = (A[i % na], B_[(j + 1) % nb], B_[j]); j += 1
        F.append(t); U.append([(V[q][0], V[q][1]) for q in t])


def vis(d=5.0, n=10, rondelle=True, fin="visserie"):
    """vis à tête bombée, six pans creux, avec sa rondelle ; base en z = 0, ouverte dessous ; 92 triangles"""
    an = lambda r, z, k, t0=0.0: [(r * d * m * math.cos(t0 + 2 * math.pi * i / k), r * d * m * math.sin(t0 + 2 * math.pi * i / k), z * d * m) for i in range(k)]; A = ([an(1.18, -.06, n), an(1.18, .18, n), an(.95, .18, n)] if rondelle else [an(.95, -.06, n)]) + [an(.66, .60, n), an(.34, .68, 6), an(.32, .30, 6)]
    V = [q for a in A for q in a]; I = []; o = 0; F, U, M = [], [], []
    for a in A: I.append(list(range(o, o + len(a)))); o += len(a)
    for z in range(len(A) - 1):
        a, b = I[z], I[z + 1]; k = len(F)
        if len(a) != len(b): _pont(a, b, F, U, V)
        else:
            mur = abs(V[a[0]][2] - V[b[0]][2]) > .8 * abs(V[a[0]][0] - V[b[0]][0]); l = math.dist(V[a[0]], V[a[1]]); h = math.dist(V[a[0]], V[b[0]])
            for i in range(len(a)):
                j = (i + 1) % len(a); F.append((a[i], a[j], b[j], b[i])); U.append([(3 + z + i * l, 0), (3 + z + i * l + l, 0), (3 + z + i * l + l, h), (3 + z + i * l, h)] if mur else [(V[q][0] + .7 * z, V[q][1]) for q in F[-1]])
        M += [fin] * (len(F) - k)
    F.append(tuple(I[-1])); U.append([(V[q][0] + 20, V[q][1]) for q in I[-1]]); return Piece().ajoute(V, F, U, M + ["fond_vis"])


def rivet(d=4.0, n=8, fin="visserie"): return revolution([(-.05 * d * m, .9 * d * m), (.22 * d * m, .82 * d * m), (.45 * d * m, .42 * d * m), (.50 * d * m, 0)], n, fin, seuil=70)
def seme(p, L): return somme([p.T(repere(np.asarray(o, float) * m, z)) for o, z in L])


def visiere(f, u0, u1, v, s=4.0, l=6.0, fin=JAUNE):
    """petite visière emboutie au-dessus d'une fente : elle part de la tôle au bord haut de la fente (v) et avance de s mm ; bouts rampants"""
    C = [(v + 3.4, -.4), (v + 1.4, .28 * s + .3), (v - .45 * l, s), (v - .5 * l - .5, s - 1.1), (v + .1, .05 * s), (v + .5, -.4)]; k = len(C); P, U = [], []; L = np.r_[0, np.cumsum([math.dist(C[i], C[(i + 1) % k]) for i in range(k)])]
    for u, g in ((u0, 1), (u1, -1)): P += [f["o"] + (u + g * 1.1 * max(z, 0)) * f["u"] + y * f["v"] + z * f["n"] for y, z in C]
    F = [(i, k + i, k + (i + 1) % k, (i + 1) % k) for i in range(k)] + [tuple(range(k)), tuple(range(k, 2 * k))[::-1]]; U = [[(0, L[i] * m), ((u1 - u0) * m, L[i] * m), ((u1 - u0) * m, L[i + 1] * m), (0, L[i + 1] * m)] for i in range(k)] + [[(50 + y * m, z * m) for y, z in C], [(60 - y * m, z * m) for y, z in C[::-1]]]
    return Piece().ajoute(np.array(P) * m, F, U, fin)


def fente(u0, u1, v0, v1, c=1.6): return [(u0 + c, v0), (u1 - c, v0), (u1, v0 + c), (u1, v1 - c), (u1 - c, v1), (u0 + c, v1), (u0, v1 - c), (u0, v0 + c)]


# ================================================================== capot
A0 = G.CAPOT["a_ar"] + 5.0                                                        # bord arrière de la tôle : le joint remplit les 5 mm qui la séparent de l'arceau
EP = G.CAPOT["ep"]; X_F, H_B = G.CAPOT["demi"], G.CAPOT["h_bas"]
# sommets relevés sur le plan du constructeur (droites ajustées, 1 mm près) : le nez et la facette de coin y sont plans, ce que G.C_CAPOT n'était pas (I à 6 mm du plan B D H)
_B, _D, _H = V3(128, 597, 384), V3(X_F, 508, 342.5), V3(X_F, 275, 410); _n = np.cross(_D - _B, _H - _B); A_I = 532.5; _I = V3(_B[0] - (_n[1] * (275 - 597) + _n[2] * (A_I - _B[2])) / _n[0], 275, A_I)
RET, R_T = 11.0, G.TUBE / 2                                                       # retour plié des bords ; rayon des tubes
O_CH = G.CHARNIERE_CAPOT[0][[2, 1]] * 25.4                                        # charnière (a, h)
OBL = (381.6, K.H_TUBE, .3103)                                                    # tube oblique du châssis (pieces_gb23_chassis.OBL) : a de son axe à la hauteur du longeron, pente da/dh ; plus haut il se cintre vers l'intérieur et passe sous le nez, axe à h 255
_oblique = lambda d: lambda h: OBL[0] + (h - OBL[1]) * OBL[2] - d * math.hypot(1, OBL[2])      # parallèle à ce tube, à d mm de son axe vers le capot : a en fonction de h
# en s'ouvrant, le bas du flanc balaie des cercles centrés sur la charnière : au-delà de 476 mm il entrerait dans le tube oblique. Le flanc s'arrête donc sur cet arc ; une joue fixe, de même jaune, garnit le petit coin derrière lui
R_ARC = 475.0; R_JOUE = R_ARC - 8.0; _sur = lambda R, h: O_CH[0] + math.sqrt(R * R - (O_CH[1] - h) ** 2)      # avance (a) du cercle de rayon R à la hauteur h
_eH = unit(_I - _H); _nH = V3(-_eH[2], 0, _eH[0]); GOU = [(3.0, 253.7), (6.5, 256.8), (11.0, 260.1), (16.0, 263.2), (22.0, 266.2), (29.0, 268.8), (38.0, 270.9), (48.0, 271.8)]      # bord bas de la facette de coin : direction, normale vers l'intérieur ; bord du gousset au-dessus du coude du tube : (distance à l'angle, hauteur), à 2,9 mm du tube


def _arc(R, h0, h1, n): t = np.linspace(math.asin((O_CH[1] - h0) / R), math.asin((O_CH[1] - h1) / R), n + 1); return np.stack([O_CH[0] + R * np.cos(t), O_CH[1] - R * np.sin(t)], 1)      # points (a, h) de l'arc, de la hauteur h0 à h1


def _bord(d):
    """bord bas du nez et des facettes de coin (h 275), reculé de d mm vers l'intérieur : fin du gousset T et angle du nez I, côté gauche"""
    s = (A_I - d - _H[2] - _nH[2] * d) / _eH[2]; return _H + _eH * GOU[-1][0] + _nH * d, _H + _nH * d + _eH * s


def _capot():
    """sommets de la tôle du capot, faces extérieures ; suffixe d : côté droit ; i : bord intérieur d'un retour"""
    S = dict(A=V3(128, 597, A0), B=_B, C=V3(X_F, 508, A0), D=_D, E=V3(X_F, H_B, A0), H=_H); k = math.tan(math.atan2(89, 90) / 2)
    S["Ei"], S["Ci"], S["Ai"] = V3(X_F - RET, H_B, A0), V3(X_F - RET, 508 - RET * k, A0), V3(128 - RET * k, 597 - RET, A0)
    a = _sur(R_JOUE - 2.5, H_B); S["R"], S["Ri"] = V3(X_F, H_B, a), V3(X_F - RET, H_B, a)      # fin du retour plié : au-delà, il heurterait la joue fixe
    for i, (p, h) in enumerate(_arc(R_ARC, H_B, O_CH[1] - math.sqrt(R_ARC ** 2 - (_H[2] - O_CH[0]) ** 2), 6)): S["c%d" % i] = V3(X_F, h, p)
    for i, (d, h) in enumerate(GOU): S["g%d" % i] = _H + _eH * d - (0, 275 - h, 0)
    S["T"], S["I"] = _bord(0.0); S["Ti"], S["Ii"] = _bord(RET); S.update({n + "d": p * (-1, 1, 1) for n, p in list(S.items())}); return S


_nz = unit(np.cross((1.0, 0, 0), _I - _B)); _nz = _nz if _nz[2] > 0 else -_nz; _vz = np.cross(_nz, (1.0, 0, 0)); H_DEC = 560.0      # normale du nez, montée du nez ; bord bas de la découpe, sur le nez (photo : 555 à 559 mm)
X_DEC, A_DEC = G.OUVERTURE_CAPOT["x"], 246.0; S_DEC = float((_B - V3(128, H_DEC, 0)) @ (0, 1, 0) / _vz[1])      # bord arrière sur la photo : 245 à 250 mm (l'anneau de levage commence à 252) ; longueur de découpe sur le nez, le long de la pente


def _deplie(P, d=0.0):
    """surface dépliée autour de l'arête du nez : (x, v), v = 0 sur l'arête, v > 0 vers l'arrière sur le dessus, v < 0 sur le nez -> point de l'espace (pouces) à d pouces de la tôle"""
    P = np.asarray(P, float).reshape(-1, 2) / m; th = math.acos(_nz[1]); r = 3.0; t = r * math.tan(th / 2); s = -P[:, 1]; X = np.empty((len(P), 3)); N = np.empty_like(X); L = r * th
    for i, (x, z) in enumerate(zip(P[:, 0], s)):
        if z <= -t: X[i], N[i] = (x, 597, _B[2] + z), (0, 1, 0)
        elif z >= t: q = _B - _vz * z; X[i], N[i] = (x, q[1], q[2]), _nz
        else: f = (z + t) / (2 * t) * th; n = V3(0, math.cos(f), math.sin(f)); c = V3(0, 597 - r, _B[2] - t); X[i], N[i] = c + r * n + (x, 0, 0), n
    return X * m, N


class CarteDecoupe(T.CarteFonction):
    """surface dépliée du dessus et du nez ; en profondeur (plus bas que le centre du pli) les profils passent l'arête en onglet au lieu de se retourner"""

    def __init__(s): super().__init__(lambda u, v: _deplie(np.stack([u, v], 1))[0], lambda u, v: _deplie(np.stack([u, v], 1))[1])

    def point(s, P, d=0.0):
        P = np.asarray(P, float).reshape(-1, 2); d = np.broadcast_to(np.asarray(d, float), (len(P),)); X, N = _deplie(P); X = X + d[:, None] * N; D = -d / m; v = P[:, 1] / m; k = math.tan(math.acos(_nz[1]) / 2)
        for i in np.flatnonzero((np.abs(v) < 3.0 * k + .02) & (D > 2.0)):
            x = V3(P[i, 0] / m, 0, 0); e = D[i] * k + .4; X[i] = (V3(0, 597, _B[2]) + x - (unit(V3(0, 1, 0) + _nz) * D[i] * math.hypot(1, k) if abs(v[i]) < .02 else V3(0, D[i], e) if v[i] > 0 else _nz * D[i] + _vz * e)) * m
        return X


CARTE_DEC = CarteDecoupe()


def contour_decoupe():
    """découpe du dessus, qui descend sur le nez comme sur la photo : contour (x, v) déplié, coins de 12 mm, points sur le pli"""
    t = 3.0 * math.tan(math.acos(_nz[1]) / 2); C = rond([(X_DEC[0], -S_DEC), (X_DEC[1], -S_DEC), (X_DEC[1], _B[2] - A_DEC), (X_DEC[0], _B[2] - A_DEC)], 12.0, 30.0); C = [(x, y) for x, y in C]; Q = []
    for i, p in enumerate(C):
        q = C[(i + 1) % len(C)]; Q.append(p)
        if p[1] * q[1] < 0: Q += [(p[0], s * t * (1 if q[1] > 0 else -1)) for s in (-1, 0, 1)]
    return Q


NEZ_L = [(sg, 74.0 + 10.0 * i) for sg in (1, -1) for i in range(7)]; NL = (7.0, 64.0, 5.8)      # ouïes du nez (modèle fourni : deux colonnes de sept, h 330 à 393) : côté, position le long de la pente depuis le bord bas ; de 7 à 64 mm du plan milieu, soit toute la largeur du nez, fente de 5,8 mm


def capot():
    S = _capot(); t = Plie(S, EP); C = contour_decoupe(); Q = {}
    for i, (x, v) in enumerate(C):                                              # sommets de la découpe : arcs sur le dessus et sur le nez ; les points du pli sont remplacés par l'arête
        if abs(v) > 2.9: Q["q%d" % i] = V3(x, 597, _B[2] - v) if v > 0 else V3(x, *(_B + _vz * v)[1:])
    t.S.update(Q); t.S["Ng"], t.S["Nd"] = V3(X_DEC[1], 597, _B[2]), V3(X_DEC[0], 597, _B[2]); dessus = ["q%d" % i for i, q in enumerate(C) if q[1] > 2.9]; bas = ["q%d" % i for i, q in enumerate(C) if q[1] < -2.9]
    t.face("dessus", ["A", "B", "Ng"] + dessus + ["Nd", "Bd", "Ad"], (0, 1, 0))      # le contour tourne dans le sens direct vu du dehors : bas droit, bas gauche, haut gauche, haut droit
    f = t.face("nez", ["B", "Ng"] + bas[::-1] + ["Nd", "Bd", "Id", "I"], _nz, o=(0, 275, A_I)); u0, u1, h = NL; f["trous"] = [fente(*sorted((sg * u0, sg * u1)), v, v + h, 1.3) for sg, v in NEZ_L]
    for c, x in (("", 1), ("d", -1)):
        j = lambda q: [n + c for n in q.split()]
        t.face("pan" + c, j("A B D C"), (x, 1, 0)); t.face("flanc" + c, j("C D H c6 c5 c4 c3 c2 c1 c0 R E"), (x, 0, 0)); t.face("coin" + c, j("B I T H D"), (x, .3, 1)); t.face("gousset" + c, j("H T " + " ".join("g%d" % i for i in range(len(GOU))[::-1]) + " c6"), (x, 0, 1)); t.face("retour bas" + c, j("E R Ri Ei"), (0, -1, 0))
    t.face("retour arriere", "E C A Ad Cd Ed Eid Cid Aid Ai Ci Ei".split(), (0, 0, -1)); t.face("retour nez", "T I Id Td Tid Iid Ii Ti".split(), (0, -1, 0))
    v = [visiere(f, *sorted((sg * (u0 - .6), sg * (u1 + .6))), b + h, 2.4, 3.6) for sg, b in NEZ_L]; return fusion([t.objet(), somme(v)])


def garniture():
    """profil de caoutchouc serti sur le bord de la découpe : lèvre de 4 mm sur la tôle, jupe de 10 mm vers l'intérieur"""
    P = [(4.0, -.3), (3.6, 1.5), (-1.4, 1.9), (-3.0, .7), (-3.0, -8.6), (-1.6, -9.8), (1.2, -8.8), (1.6, -2.6), (4.0, -2.6)]; return T.moulure(CARTE_DEC, np.array(contour_decoupe()) * m, [(e * m, d * m) for e, d in P], "joint_caoutchouc", bord=(90.0, 90.0))


# ------------------------------------------------------------------ joint du bord bas et du bord arrière
def _boudin(h=5.4, pied=.35): return [(e * m, d * m) for e, d in ((-4.6, pied), (-4.6, 3.6 - h), (-3.0, 1.1 - h), (0, -h), (3.0, 1.1 - h), (4.6, 3.6 - h), (4.6, pied))]      # (écart en travers, saillie) : talon collé, bulbe de h mm


def _ligne(P, r, pas=45.0): return coude([np.asarray(q, float) for q in P], r, pas)      # ligne plane (n, 2) à coins arrondis
def _profil(y):
    """demi-contour gauche du capot vu de face (x, h), reculé de y, du bas du pan au dessus"""
    k = y * math.tan(math.atan2(89, 90) / 2); return [(X_F - y, 508 - k), (128 - k, 597 - y)]


def _bout_bout(P): return np.array([*P, *[(-x, z) for x, z in P[::-1]]], float)      # ligne gauche -> ligne entière, de gauche à droite


Y_J = 6.2                                                                         # retrait de l'axe du joint sous le bord de la tôle


def joint_capot():
    """joints collés sur le capot : retour arrière contre l'arceau, bord bas du nez sur le tube avant ; profil en U serti sur le bord courbe des goussets"""
    L = [T.moulure(T.CartePlane((0, 0, A0 * m), (1, 0, 0), (0, 1, 0)), _ligne(_bout_bout([(X_F - Y_J, H_B + 1.0), *_profil(Y_J)]), 8.0) * m, _boudin(), "joint_caoutchouc", ferme=False)]
    L.append(T.moulure(T.CartePlane((0, 275 * m, 0), (1, 0, 0), (0, 0, -1)), _bout_bout([(p[0], -p[2]) for p in _bord(Y_J)]) * m, _boudin(6.6), "joint_caoutchouc", ferme=False))
    p = T.moulure(T.CartePlane(_H * m, -_eH, (0, 1, 0)), np.array([(-d, h - 275) for d, h in [(1.6, 252.3)] + GOU]) * m, [(e * m, d * m) for e, d in ((-1.6, .5), (-1.6, -1.9), (-.8, -2.8), (3.4, -2.8), (3.4, 1.3), (-.8, 1.3))], "joint_caoutchouc", ferme=False); return somme(L + [p, _deux(p)])


def joint_bas():
    """joints collés sur le longeron et sur le tube oblique : le bord du capot et la joue fixe s'y posent ; ils restent en place quand le capot s'ouvre"""
    h = K.H_TUBE + R_T - .1; f = _oblique(R_T - .1); g_ = lambda P, e: T.moulure(T.CartePlane((sg * (X_F - Y_J) * m, 0, 0), (0, 0, 1), (0, 1, 0)), np.array(P) * m, [(d, -z) for z, d in _boudin(e, 1.6)], "joint_caoutchouc", ferme=False); L = []
    for sg in (1, -1): L += [g_([(A0 - 3.5, h), (_oblique(D_OB - .6)(H_B - 5), h)], H_B + .5 - h), g_([(f(h + 2), h + 2), (f(H_JOUE + 1), H_JOUE + 1)], D_OB - R_T + .5)]
    return somme(L)


D_OB = R_T + 4.6                                                                  # bord oblique de la joue : à 18,6 mm de l'axe du tube (même valeur que le châssis)


def _coin_joue():
    h = 230.0
    for _ in range(40): h = O_CH[1] - math.sqrt(R_JOUE ** 2 - (_oblique(D_OB)(h) - O_CH[0]) ** 2)
    return h


H_JOUE = _coin_joue()                                                             # haut de la joue : rencontre de son arc et de son bord oblique


def joue(sg):
    """joue fixe du coin avant : elle garnit la tôle entre l'arc du capot et le tube oblique ; le flanc glisse 0,4 mm devant elle"""
    x = X_F - EP - .4; f = _oblique(D_OB); S = dict(F=V3(x, H_B, f(H_B)), T=V3(x, H_JOUE, f(H_JOUE)), Fi=V3(x - 10, H_B, f(H_B)), Ti=V3(x - 10, H_JOUE, f(H_JOUE)))
    for i, (p, h) in enumerate(_arc(R_JOUE, H_B, H_JOUE, 5)[:-1]): S["b%d" % i] = V3(x, h, p)
    S["b0i"] = S["b0"] - (10, 0, 0); t = Plie({n: p * (sg, 1, 1) for n, p in S.items()}, EP); t.face("joue", "F T b4 b3 b2 b1 b0", (sg, 0, 0)); t.face("pied", "b0 F Fi b0i", (0, -1, 0)); t.face("oblique", "F T Ti Fi", (0, -.3, 1)); return t.objet()


def vis_joues(): f = _oblique(D_OB); return seme(vis(5.0, 10), [((s * (X_F - EP - .4), H_B + 16, f(H_B + 16) - 17), (s, 0, 0)) for s in (1, -1)])


# ------------------------------------------------------------------ dedans : raidisseurs, mousses, pattes du vérin
A_RAID = (140.0, 225.0)


def raidisseurs():
    """deux profils en oméga soudés sous le dessus, d'un pli à l'autre ; rien sous les pans : le pot et le filtre à air y passent à moins de 5 mm"""
    C = np.array([(119.0, 597 - EP), (-119.0, 597 - EP)]) * m; prof = [(-.12, -15), (-.12, 15), (-1.4, 15), (-1.5, 8.6), (-8.6, 6.4), (-8.6, -6.4), (-1.5, -8.6), (-1.4, -15)]      # parcours de gauche à droite : la peau est à droite du parcours
    return somme([T.moulure(T.CartePlane((0, 0, a * m), (1, 0, 0), (0, 1, 0)), C, [(e * m, d * m) for e, d in prof], DEDANS, ferme=False) for a in A_RAID])


def mousses():
    """matelas de mousse noire à film d'aluminium : flanc droit 10 mm, flanc gauche 6 mm (le vérin passe devant), dessous du dessus 8 mm"""
    L = []; q = [tuple(z) for z in _arc(R_JOUE - 8.0, 190.0, 262.0, 4)]; C = rond([(120, 190), *q, (391, 284), (352, 458), (120, 458)], [9, 0, 0, 0, 0, 5, 9, 9, 9], 45.0); x = X_F - EP - .15
    L.append(bl(C, 0, 10.0, 2.0, GOMME, R_X, bas=0, haut=ALU).T(_pose_x(-x, 1))); L.append(bl(C, 0, 6.0, 1.6, GOMME, R_X, bas=0, haut=ALU).T(_pose_x(x, -1)))
    L.append(bl(carre(-112, 112, 157, 208, 8.0, 45.0), 0, 8.0, 1.8, GOMME, R_H, bas=0, haut=ALU).T(_pose_h(597 - EP - .15, -1))); return somme(L)


def _pose_x(x, s): M = np.eye(4); M[0, 0] = s; M[0, 3] = x * m; return M
def _pose_h(h, s): M = np.eye(4); M[1, 1] = s; M[1, 3] = h * m; return M


def agrafes():
    """boutons de retenue des mousses"""
    p = revolution([(-.3 * m, 5.6 * m), (1.6 * m, 5.2 * m), (3.0 * m, 0)], 8, "plastique_noir", seuil=60); x = X_F - EP; L = [((s * (x - e), h, a), (-s, 0, 0)) for s, e in ((-1, 10.1), (1, 6.1)) for h, a in ((214, 142), (238, 330), (434, 142), (434, 336))] + [((s * 90, 597 - EP - 8.1, 182), (0, -1, 0)) for s in (-1, 1)]; return seme(p, L)


# ------------------------------------------------------------------ charnières
X_CH, L_CH = 108.0, 24.0; AX = G.CHARNIERE_CAPOT[0] * 25.4; R_N = 5.3             # milieu et largeur d'une charnière (photo : patte claire vers x -105, entre l'arceau et le coin du capot), axe, rayon des nœuds


def _charniere(fixe):
    h0 = AX[1] - R_N; L = []; w = L_CH / 2; c = 4.0                               # nœud du milieu (capot) de 2 c, deux nœuds fixes de part et d'autre
    for s in (1, -1):
        x = s * X_CH
        if fixe: C = [(-w + 2, 71), (w - 2, 71), (w, 73), (w, 93.5), (c + .5, 93.5), (c + .5, 86), (-c - .5, 86), (-c - .5, 93.5), (-w, 93.5), (-w, 73)]; N = ((-w, -c - .4), (c + .4, w)); z0 = h0 - .1
        else: C = [(-w + 2.5, 127), (-w, 124.5), (-w, 98.7), (-c, 98.3), (-c, 95.2), (c, 95.2), (c, 98.3), (w, 98.7), (w, 124.5), (w - 2.5, 127)]; N = ((-c, c),); z0 = G.CAPOT["h_haut"] + .1
        L.append(bl([(x + p, q) for p, q in C], z0, h0 + 2.0, .5, JAUNE, R_H, bas=0)); L += [rv([(a, 0), (a, R_N), (b, R_N), (b, 0)], 12, JAUNE, (x, AX[1], AX[2]), (1, 0, 0), seuil=60) for a, b in N]
        if fixe: L += [rv([(z - .1, 0), (z - .1, 3.2), (z + .9, 2.8), (z + 1.6, 0)] if d > 0 else [(-z - 1.6, 0), (-z - .9, 2.8), (-z + .1, 3.2), (-z + .1, 0)], 8, "inox", (x, AX[1], AX[2]), (1, 0, 0), seuil=50) for z, d in ((w, 1), (w, -1))]
    return somme(L)


def vis_charnieres(fixe): z = AX[1] - R_N + 2.0; return seme(vis(4.0, 8, False), [((s * X_CH + q, z, 78.0 if fixe else 117.5), (0, 1, 0)) for s in (1, -1) for q in (-6.5, 6.5)])


# ------------------------------------------------------------------ vérin à gaz
def verin(corps):
    A, B = K.VERIN_A, K.VERIN_B; d = unit(B - A); L = K.L_VERIN; o, z = (A, d) if corps else (B, -d); p = rv([(-6.2, 0), (-6.2, 5.6), (-5.4, 6.4), (5.0, 6.4), (5.8, 5.6), (5.8, 0)], 12, "plastique_noir", o, (1, 0, 0), seuil=50)      # logement de rotule, le long de l'axe du téton
    if corps: return p + rv([(4.5, 3.6), (12, 3.6), (12, 5.4), (13, 6.0), (L - 27, 6.0), (L - 23, 5.0), (L - 21, 5.0), (L - 19.5, 4.2), (L - 19.5, 0)], 14, NOIR, o, z, seuil=40)
    return p + rv([(4.5, 3.8), (14, 3.8), (15.5, 3.0), (15.5, 2.6), (262, 2.6), (262, 0)], 10, "acier_poli", o, z, fins=["plastique_noir"] * 3 + ["acier_poli"] * 2, seuil=40)


def patte_fixe():
    """plat soudé contre le bout relevé de la traverse avant du châssis (face intérieure à x 193,5) : il porte la rotule basse du vérin"""
    A = K.VERIN_A; x = A[0] + 9.4; C = rond([(A[2] - 14, 134), (A[2] + 14, 134), (A[2] + 11, A[1] + 11), (A[2] - 11, A[1] + 11)], [2, 2, 8, 8], 45.0); return bl(C, x, x + 3.0, .5, JAUNE, R_X) + rv([(-1.0, 3.4), (3.2, 3.4), (3.2, 5.2), (6.4, 5.2)], 10, ZINC, (x, A[1], A[2]), (-1, 0, 0), seuil=40)


def patte_mobile():
    B = K.VERIN_B; x = X_F - EP; C = rond([(B[2] - 14, B[1] - 14), (B[2] + 14, B[1] - 14), (B[2] + 14, B[1] + 14), (B[2] - 14, B[1] + 14)], 5.0, 45.0); return bl(C, x - 3.0, x - .1, .5, DEDANS, R_X) + rv([(-1.0, 3.4), (3.0, 3.4), (3.0, 5.2), (6.2, 5.2)], 10, ZINC, (x - 3.0, B[1], B[2]), (-1, 0, 0), seuil=40)


# ------------------------------------------------------------------ grenouillères : tout est dessiné à gauche, puis reproduit à droite par symétrie
def _deux(p): return p.T(MIR)
AV, (PX, PH), (TX, TH), (BX, BH), DH = K.A_V, K.PIVOT_V, K.TOURILLON, K.BARRE, K.DH


def platine():
    """platine vissée au longeron, avec l'oreille centrale qui porte l'axe du levier"""
    C = carre(AV - 19, AV + 19, 115 + DH, 163 + DH, 5.0, 45.0); p = bl(C, 227.3, 230.3, .6, ZINC, R_X); o = [(229.8, PH - 6.5), (PX - 3, PH - 6.5), (PX + 5.6, PH - 3.0), (PX + 5.6, PH + 3.4), (PX - 2, PH + 7.0), (229.8, PH + 10.0)]; return p + bl(o, AV - 3.8, AV + 3.8, .5, ZINC, R_A) + seme(vis(5.0, 10, False), [((230.2, 124.5 + DH, AV + s * 12), (1, 0, 0)) for s in (-1, 1)])


def levier():
    """levier d'acier clair à poignée noire en T (couleurs du modèle fourni) : deux joues autour de l'oreille, corps plein, poignée"""
    J = [(TX - 4.6, TH - 1.5), (TX - 1.0, TH - 4.6), (TX + 3.0, TH - 3.0), (TX + 4.8, TH + 3), (PX + 6.5, 170 + DH), (PX - 4.5, 170 + DH), (PX - 6.0, PH + 1)]; p = bl(J, AV + 4.4, AV + 9.2, .6, "inox", R_A) + bl(J, AV - 9.2, AV - 4.4, .6, "inox", R_A)
    p = p + bl([(PX - 4.4, 166 + DH), (PX + 6.6, 166 + DH), (PX + 5.4, 206 + DH), (PX - 3.0, 206 + DH)], AV - 9.2, AV + 9.2, 1.2, "inox", R_A) + bl(rond([(PX - 7, 204 + DH), (PX + 8.5, 204 + DH), (PX + 9.5, 214 + DH), (PX - 6, 214.5 + DH)], 2.5, 45.0), AV - 19, AV + 19, 2.0, "plastique_noir", R_A)
    return p + rv([(-10.0, 0), (-10.0, 2.6), (-9.0, 3.4), (-9.0, 2.4), (9.0, 2.4), (9.0, 3.4), (10.0, 2.6), (10.0, 0)], 8, "inox", (PX, PH, AV), (0, 0, 1), seuil=50)


def etrier():
    """étrier d'acier de 4 mm : deux branches de part et d'autre du levier, barre haute dans le crochet"""
    P = [(TX, TH, AV + 7.0), (TX, TH, AV + 12.6), (BX, BH, AV + 12.6), (BX, BH, AV - 12.6), (TX, TH, AV - 12.6), (TX, TH, AV - 7.0)]; return balaye(coude([G.pt(*q) for q in P], 3.2 * m, 45.0), 2.0 * m, 7, "inox_poli")


def crochet():
    """crochet riveté au bas du flanc du capot : la barre de l'étrier s'y assied"""
    x = X_F + .15; C = [(x, BH + 17.5), (x, BH - 7), (x + 8.6, BH - 5.3), (x + 11.4, BH - 2.5), (x + 11.4, BH + 2.1), (x + 9.0, BH + 2.5), (x + 8.8, BH - 1.3), (x + 6.2, BH - 2.6), (x + 3.0, BH - 2.3), (x + 2.6, BH + 17.5)]; return bl(C, AV - 9.4, AV + 9.4, .4, ZINC, R_A) + seme(rivet(4.0, 8), [((x + 2.6, BH + 11.5, AV + s * 5.4), (1, 0, 0)) for s in (-1, 1)])


def vis_capot():
    """vis à tête bombée des quatre coins de chaque flanc et de l'avant du dessus (modèle fourni) : elles tiennent les raidisseurs et les mousses"""
    return seme(vis(5.0, 10), [((s * X_F, h, a), (s, 0, 0)) for s in (1, -1) for h, a in ((486, 322), (480, 116), (190, 116))] + [((s * 105, 597, 366), (0, 1, 0)) for s in (1, -1)])


# ================================================================== grand bac
Q = G.BAC; AR, AV_B = Q["a"]; XB, XF, HF, HP, HH, HR, AP, BO = Q["demi"], Q["demi_fond"], Q["h_fond"] - Q["ep"], Q["h_pli"], Q["h_haut"], Q["h_haut_ar"], Q["a_pente"], Q["bord"]      # cotes extérieures ; HF : dessous de la tôle


def bac():
    pe = (HH - HR) / (AP - AR); hs = lambda a: HR + (a - AR) * pe                 # montée du bord entre l'arrière et le palier
    S = dict(a=V3(XF, HF, AR), b=V3(XB, HP, AR), c=V3(XB, HR, AR), d=V3(XB, HH, AP), e=V3(XB, HH, AV_B), f=V3(XB, HP, AV_B), g=V3(XF, HF, AV_B), ci=V3(XB - BO, hs(AR + BO), AR + BO), di=V3(XB - BO, HH, AP), ei=V3(XB - BO, HH, AV_B - BO)); S.update({n + "x": p * (-1, 1, 1) for n, p in list(S.items())}); t = Plie(S, Q["ep"], 4.0, 1.5)
    rd = lambda x, y, r, n: [(x + r * math.cos(2 * math.pi * i / n), y + r * math.sin(2 * math.pi * i / n)) for i in range(n)]
    for c, x in (("", 1), ("x", -1)):
        j = lambda q: [n + c for n in q.split()]
        t.face("flanc" + c, j("b c d e f"), (x, 0, 0)); t.face("pan" + c, j("a b f g"), (x, -1, 0))
    f = t.face("arriere", "a b c cx bx ax".split(), (0, 0, -1), o=(0, HF, AR)); so = t.plat(f, V3(G.SORTIE["x"], G.SORTIE["h"], AR)); f["trous"] = [rd(*so, G.SORTIE["d"] / 2, 28)]; t.face("avant", "g f e ex fx gx".split(), (0, 0, 1))
    f = t.face("fond", "a g gx ax".split(), (0, -1, 0), o=(0, HF, (AR + AV_B) / 2)); f["trous"] = [rd(x, y, 5.0, 10) for x, y in ((-150, 150), (150, 150), (0, -140))]
    t.face("ourlet arriere", "c d di ci cix dix dx cx".split(), (0, 1, 0)); t.face("ourlet avant", "d e ex dx dix eix ei di".split(), (0, 1, 0)); return t.objet()


def soudures_bac():
    """cordons des quatre arêtes verticales, meulés et peints ; ils meurent dans la tôle aux deux bouts"""
    L = []
    for a, s in ((AR, 1), (AV_B, -1)):
        for x in (1, -1):
            hh = HR if a == AR else HH; q = 1.35; P = [(x * (XF - q), HF + 3.5, a + s * q), (x * (XB - q), HP, a + s * q), (x * (XB - q), hh - 4.4, a + s * q)]; q = coude([G.pt(*z) for z in P], 6 * m, 50.0); q = [q[0], q[0] + unit(q[1] - q[0]) * 8 * m, *q[1:-1], q[-1] + unit(q[-2] - q[-1]) * 9 * m, q[-1]]; L.append(balaye(q, [.25 * m] + [2.0 * m] * (len(q) - 2) + [.25 * m], 6, JAUNE))
    return somme(L)


def tapis():
    """tapis de caoutchouc strié au fond du bac"""
    n, pas, y0, y1, ym = 20, 19.8, Q["h_fond"] + .2, Q["h_fond"] + 2.6, Q["h_fond"] + 4.4; x0 = -pas * n / 2; C = [(x0, y0), (-x0, y0)]
    for i in range(n)[::-1]: x = x0 + pas * i; C += [(x + 16.4, y1), (x + 15.4, ym), (x + 4.4, ym), (x + 3.4, y1)]
    return bl(C, AR + 8, AV_B - 8, 0, GOMME, R_A)


def _appuis(): u = G.SUPPORT_BAC["x"]; return [(s * u, a) for s in (1, -1) for a in (-596.0, -372.0)]
def cales(): h = G.SUPPORT_BAC["h"] + G.SUPPORT_BAC["d"] / 2; return somme([bl(carre(x - 12, x + 12, a - 20, a + 20, 3.0, 90.0), h - .4, HF - .05, 0, GOMME, R_H) for x, a in _appuis()])
def boulons_bac(): return seme(vis(8.0, 8), [((x, Q["h_fond"] + 4.4, a), (0, 1, 0)) for x, a in _appuis()])
def vis_bac(): return seme(vis(5.0, 10, True, "cadmium_jaune"), [((s * XB, h, a), (s, 0, 0)) for s in (1, -1) for h, a in ((758, -617), (806, -297), (568, -617), (568, -297))])


# ================================================================== bac gauche
W = G.BAC_G; XI, XE = W["x"]; GA, GV = W["a"][0], min(W["a"][1], G.ARCEAU_AV["a"] - G.ARCEAU_AV["d"] / 2 - 1.6); HI, HE, F1, F2, (C1, C2) = W["h_int"], W["h_ext"], W["h_fond_ar"], W["h_fond_av"], W["a_cassure"]; X_J, H_J0, H_J1 = 232.0, 508.0, 558.0      # bout avant juste derrière l'arceau : photo a 60 +- 8 mm, modèle fourni ; la paroi intérieure s'écarte vers l'extérieur sous h 558 pour laisser passer les montants des arceaux (x 232 en bas)
BG = 11.0


def _fentes_g():
    a0, a1 = G.PERSIENNES["a"]; h0, h1 = G.PERSIENNES["h"]; n = G.PERSIENNES["fentes"]; e = 17.0; l = (a1 - a0 - e) / 2; pas = (h1 - h0 - 12.4) / (n - 1); return [(a0 + c * (l + e), a0 + c * (l + e) + l, h0 + i * pas, h0 + i * pas + 12.4) for c in range(2) for i in range(n)]


def bac_g():
    pe = (HE - HI) / (XE - XI); hs = lambda x: HI + (x - XI) * pe; S = {}
    for n, a, F in (("r", GA, F1), ("v", GV, F2)): S.update({n + "i": V3(XI, HI, a), n + "j": V3(XI, H_J1, a), n + "k": V3(X_J, H_J0, a), n + "b": V3(X_J, F, a), n + "e": V3(XE, F, a), n + "h": V3(XE, HE, a)}); g = BG if n == "r" else -BG; S.update({n + "io": V3(XI + BG, hs(XI + BG), a + g), n + "ho": V3(XE - BG, hs(XE - BG), a + g)})
    S.update(b1=V3(X_J, F1, C1), e1=V3(XE, F1, C1), b2=V3(X_J, F2, C2), e2=V3(XE, F2, C2)); t = Plie(S, W["ep"]); f = t.face("dehors", "rh re e1 e2 ve vh".split(), (1, 0, 0), o=(XE, 0, 0)); fe = _fentes_g(); f["trous"] = [fente(-a1, -a0, h0, h1, 2.2) for a0, a1, h0, h1 in fe]
    t.face("fond arriere", "rb re e1 b1".split(), (0, -1, 0)); t.face("fond pente", "b1 e1 e2 b2".split(), (0, -1, -.5)); t.face("fond avant", "b2 e2 ve vb".split(), (0, -1, 0)); t.face("dedans bas", "rk rb b1 b2 vb vk".split(), (-1, 0, 0)); t.face("dedans pan", "rj rk vk vj".split(), (-1, -1, 0)); t.face("dedans haut", "ri rj vj vi".split(), (-1, 0, 0))
    t.face("bout arriere", "ri rj rk rb re rh".split(), (0, 0, -1)); t.face("bout avant", "vi vj vk vb ve vh".split(), (0, 0, 1)); o = t.face("ourlet", "ri rh vh vi".split(), (.4, 1, 0)); o["trous"] = [np.array(rond(T.direct(t.plat(o, np.array([S[n] for n in ("rio", "rho", "vho", "vio")]))), 6.0, 45.0))]
    return fusion([t.objet(), somme([visiere(f, -a1 - .8, -a0 + .8, h1, 3.8, 4.6) for a0, a1, h0, h1 in fe])])


def fond_noir_g():
    """tôle pare-pluie noire derrière les persiennes, bords haut et bas pliés vers la paroi, où ils sont soudés"""
    a0, a1 = G.PERSIENNES["a"]; h0, h1 = G.PERSIENNES["h"]; e = XE - W["ep"] + .6; return bl([(XE - 13.0, h0 - 14), (e, h0 - 14), (e, h0 - 12.8), (XE - 11.8, h0 - 12.8), (XE - 11.8, h1 + 8.8), (e, h1 + 8.8), (e, h1 + 10), (XE - 13.0, h1 + 10)], a0 - 9, a1 + 9, 0, SOMBRE, R_A)


def garniture_g():
    """jonc de caoutchouc en U serti sur le bord de l'ourlet"""
    pe = (HE - HI) / (XE - XI); c = math.hypot(1, pe); u = V3(1, pe, 0) / c; k = T.CartePlane((XI * m, HI * m, 0), u, (0, 0, -1)); C = np.array([(BG * c, -(GV - BG)), ((XE - XI - BG) * c, -(GV - BG)), ((XE - XI - BG) * c, -(GA + BG)), (BG * c, -(GA + BG))]) * m
    P = [(3.4, 1.0), (1.8, 1.9), (-1.6, 1.9), (-2.8, .7), (-2.8, -2.6), (-1.6, -3.6), (1.8, -3.6), (3.4, -2.7)]; return T.moulure(k, T.arrondi(C, 6 * m, pas=5 * m), [(e * m, d * m) for e, d in P], "joint_caoutchouc")


def _pattes_g(): return [(h, a, s) for a, s in ((G.ARCEAU_AV["a"] - G.ARCEAU_AV["d"] / 2 - .1, -1), (G.ARCEAU_AR["a"] + G.ARCEAU_AR["d"] / 2 + .1, 1)) for h in (344.0, 462.0)]


def pattes_g():
    """quatre équerres : une aile soudée sur la paroi du bac, l'autre vissée sur le montant de l'arceau"""
    L = []
    for h, a, s in _pattes_g(): C = [(X_J + .3, a), (191, a), (191, a + s * 3), (X_J - 2.7, a + s * 3), (X_J - 2.7, a + s * 30), (X_J + .3, a + s * 30)]; L.append(bl(C, h - 14, h + 14, .4, JAUNE, R_H))
    return somme(L)


def vis_g(): return seme(vis(5.6, 8, False), [((203, h, a + s * 3), (0, 0, s)) for h, a, s in _pattes_g()])


# ================================================================== assemblage
def pieces():
    L = []

    def a(nom, p, libelle, ref, ecl=(0, 0, 0), os_="CHARIOT", **k):
        if p is not None: L.append(dict(p=p, nom=nom, os_=os_, libelle=libelle, ref=ref, eclate=ecl, atlas="P", **k))
    C = dict(os_="CAPOT"); O = dict(ouvert=1)
    a("CAR_CAPOT", capot(), "Capot du moteur : tôle d'acier pliée de 1,5 mm, prises d'air du nez", "[P] plan coté, [V] photo ; ouïes [M]", (0, 14, 6), **C)
    a("CAR_CAPOT_GARNITURE", garniture(), "Garniture de caoutchouc de la découpe : l'anneau de levage et le bouchon du réservoir restent accessibles", "[V] photo", (0, 17, 7), **C)
    a("CAR_CAPOT_JOINT", joint_capot(), "Joint tubulaire du capot : bord arrière et bas du nez", "[V] ligne noire de la photo", (0, 11, 6), **C); a("CAR_JOINT_BAS", joint_bas(), "Joint tubulaire du bas, collé sur les longerons et les tubes obliques", "[V] ligne noire de la photo ; [M] bande noire", (0, 4, 3))
    for n, sg in (("G", 1), ("D", -1)): a("CAR_JOUE_" + n, joue(sg), "Joue fixe du coin avant %s : le flanc du capot glisse devant en s'ouvrant" % ("gauche" if sg > 0 else "droit"), "[E] coin du flanc de la photo, séparé du capot pour qu'il s'ouvre sans toucher le tube", (4 * sg, 2, 4))
    a("CAR_VIS_JOUES", vis_joues(), "Vis des joues fixes", "[M] vis basses avant du capot", (0, 2, 6), niv=1, **O)
    a("CAR_CAPOT_RAIDISSEURS", raidisseurs(), "Raidisseurs en oméga du capot", "[E]", (0, 9, 6), densite=.6, **C); a("CAR_CAPOT_MOUSSE", mousses(), "Mousses insonorisantes à film d'aluminium", "[E]", (0, 7, 6), densite=.6, **C); a("CAR_CAPOT_AGRAFES", agrafes(), "Boutons de retenue des mousses", "[E]", (0, 6, 6), niv=1, **C, **O)
    a("CAR_VIS_CAPOT", vis_capot(), "Vis des raidisseurs et des mousses du capot", "[M] modèle fourni", (0, 18, 6), niv=1, **C, **O)
    a("CAR_CHARNIERE_FIXE", _charniere(True), "Charnières du capot, côté arceau, avec leur broche", "[E] rien de visible sur la photo", (0, 5, 0)); a("CAR_CHARNIERE_MOBILE", _charniere(False), "Charnières du capot, côté capot", "[E]", (0, 16, 4), **C)
    a("CAR_VIS_CHARNIERE_FIXE", vis_charnieres(True), "Vis des charnières sur l'arceau", "[E]", (0, 7, 0), niv=1, **O); a("CAR_VIS_CHARNIERE_MOBILE", vis_charnieres(False), "Vis des charnières sur le capot", "[M] vis arrière du dessus du modèle fourni, reculées sous la charnière", (0, 19, 4), niv=1, **C, **O)
    a("CAR_VERIN_CORPS", verin(True), "Vérin à gaz : il tient le capot ouvert (corps)", "[E] course 213 mm", (5, 6, 0), "VERIN_CORPS", **O); a("CAR_VERIN_TIGE", verin(False), "Vérin à gaz (tige)", "[E]", (5, 9, 3), "VERIN_TIGE", **O)
    a("CAR_VERIN_PATTE_FIXE", patte_fixe(), "Patte basse du vérin, soudée au bout de la traverse avant", "[E]", (3, 3, 0), **O); a("CAR_VERIN_PATTE_MOBILE", patte_mobile(), "Patte haute du vérin, soudée sur le flanc du capot", "[E]", (3, 10, 4), **C, **O)
    for n, f, e in (("G", lambda p: p, 1), ("D", _deux, -1)):
        c = "gauche" if e > 0 else "droite"; a("CAR_PLATINE_" + n, f(platine()), "Platine de la grenouillère %s, vissée au longeron" % c, "[V] photo, G.VERROU_CAPOT ; détail [E]", (4 * e, 0, 0), **O); a("CAR_LEVIER_" + n, f(levier()), "Levier de la grenouillère %s, poignée en T" % c, "[V] photo", (7 * e, 0, 0), "VERROU_" + n); a("CAR_ETRIER_" + n, f(etrier()), "Étrier d'acier de la grenouillère %s" % c, "[V] points brillants de la photo", (9 * e, 1, 0), "ETRIER_" + n)
        a("CAR_CROCHET_" + n, f(crochet()), "Crochet du capot, côté %s" % ("gauche" if e > 0 else "droit"), "[E]", (3 * e, 12, 5), **C, **O)
    a("CAR_BAC", bac(), "Grand bac du câble 28 V : tôle d'acier pliée de 2 mm", "[P] plan coté, [V] photo", (0, 12, -8)); a("CAR_BAC_SOUDURES", soudures_bac(), "Cordons de soudure du grand bac, meulés et peints", "[E]", (0, 12, -8)); a("CAR_BAC_TAPIS", tapis(), "Tapis de caoutchouc strié du grand bac", "[E]", (0, 17, -8), densite=.6)
    a("CAR_BAC_CALES", cales(), "Cales de caoutchouc entre le grand bac et ses deux tubes", "[E]", (0, 5, -8)); a("CAR_BAC_BOULONS", boulons_bac(), "Boulons de fixation du grand bac", "[E]", (0, 20, -8), niv=1, **O); a("CAR_VIS_BAC", vis_bac(), "Vis des coins du grand bac", "[M] modèle fourni", (0, 13, -8), niv=1, **O)
    a("CAR_BAC_G", bac_g(), "Bac gauche du câble alternatif, avec ses persiennes", "[P] plan coté, [M] persiennes du modèle fourni ; paroi intérieure [E]", (10, 3, 0)); a("CAR_BAC_G_FOND_NOIR", fond_noir_g(), "Tôle pare-pluie noire derrière les persiennes", "[E]", (8, 3, 0), densite=.6); a("CAR_BAC_G_GARNITURE", garniture_g(), "Garniture de caoutchouc du bord du bac gauche", "[E]", (10, 6, 0))
    a("CAR_BAC_G_PATTES", pattes_g(), "Équerres du bac gauche sur les arceaux", "[E]", (6, 0, 0)); a("CAR_VIS_BAC_G", vis_g(), "Vis des équerres du bac gauche", "[E]", (4, 0, 0), niv=1, **O)
    return L
