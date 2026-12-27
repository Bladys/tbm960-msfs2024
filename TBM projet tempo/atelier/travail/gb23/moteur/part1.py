# -*- coding: utf-8 -*-
"""Moteur du groupe de parc Guinault GB2/3 : diesel monocylindre Lombardini 15 LD, alternateur, échappement, organes électriques et faisceaux.

Sources : plan coté du moteur (refs/15LD350_cotes.png, 3,715 pixels par mm sur mes agrandissements : trois vues), photos du 15 LD (face, trois quarts, dessus), photo du vrai GB2/3 (caméra calée sur 18 repères) et plan du chariot.
Tout est en MILLIMÈTRES dans les appels, converti en pouces par les petites fonctions ci-dessous (m = 1/25,4).
Repère du moteur (E) : x = gauche du chariot, y = hauteur au-dessus de la face des pieds, z = vers l'avant depuis l'axe du cylindre ; E -> H par ME. Vu de l'avant (lanceur), x > 0 est à droite de l'image, comme sur la vue de gauche du plan coté.
Vilebrequin : x 0, y 133,5. Lanceur et ventilateur à l'avant, prise de force et alternateur à l'arrière, réservoir en travers devant, filtre à air à droite du chariot (x < 0), pot à gauche (x > 0)."""
import math
import numpy as np
import cotes_gb23 as G
import formes as B, fonte as C, tolerie as T
from geo import Piece, somme, revolution, extrusion, objet, garde_sens, tra, rot
from formes import repere, adouci, rect, rentre, balaye, souple, coude, allege, enveloppe

m = 1 / 25.4; PI = math.pi; DECORS, LIGNES, FEUX = [], [], []
AX = G.MOTEUR["h_axe"] - G.MOTEUR["h_pieds"]                                      # hauteur du vilebrequin au-dessus des pieds : 133,5
ME = tra(0, G.MOTEUR["h_pieds"] * m, G.MOTEUR["a"] * m)                           # moteur -> chariot
NOIR, ALU, PLAST, VIS = "gb_noir_moteur", "gb_carter", "plastique_noir", "visserie"


def _M(X, Y, Z): M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2] = X, Y, Z; return M


FAV, FAR = np.eye(4), _M((-1, 0, 0), (0, 1, 0), (0, 0, -1))                       # plans de dessin : face avant (x, y) ; arrière (-x, y)
FD, FG = _M((0, 0, 1), (0, 1, 0), (-1, 0, 0)), _M((0, 0, -1), (0, 1, 0), (1, 0, 0))      # côté droit : (z, y), sortant vers -x ; côté gauche : (-z, y), sortant vers +x
FH, FB = _M((1, 0, 0), (0, 0, -1), (0, 1, 0)), _M((1, 0, 0), (0, 0, 1), (0, -1, 0))      # dessus : (x, -z) ; dessous : (x, z)


# ================================================================== outils, en millimètres
def P3(p): return tuple(float(q) * m for q in p)
def rp(p, z, x=None): return repere(P3(p), z, x)
def _c(C_): return [(x * m, y * m) for x, y in C_]


def rv(profil, n, fin, M=None, **k):
    """solide de révolution, profil [(z, r)] en mm"""
    p = revolution([(a * m, r * m) for a, r in profil], n, fin, **k); return p if M is None else p.T(M)


def ex(C_, a, b, fin, trous=(), fc=None, M=None):
    p = extrusion(_c(C_), a * m, b * m, [_c(t) for t in trous], fin, fc); return p if M is None else p.T(M)


def bl(C_, a, b, c, fin, bas=0.0, trous=(), fh=None, M=None):
    """extrusion à arêtes chanfreinées (c dessus, bas dessous)"""
    p = B.bloc(_c(C_), a * m, b * m, c * m, fin, bas * m, [_c(t) for t in trous], fh); return p if M is None else p.T(M)


def an(C_, niveaux, fins, M=None, bouts=(True, True), coupe=9.0):
    """volume fait d'un contour repris à plusieurs niveaux [(retrait, z)] ; une finition par étage. Les flancs sont coupés en îlots de 9 pouces au plus."""
    C_ = [tuple(q) for q in C_]
    if T.aire(np.array(C_)) < 0: C_ = C_[::-1]
    k = len(C_); fins = [fins] if isinstance(fins, str) else list(fins); fins = fins + [fins[-1]] * (len(niveaux) - len(fins)); V, F, U, X = [], [], [], []; Pr = np.r_[0, np.cumsum([math.dist(C_[i], C_[(i + 1) % k]) for i in range(k)])] * m; h = 0.0
    for d, z in niveaux: V += [(x * m, y * m, z * m) for x, y in (rentre(C_, d) if d else C_)]
    for a in range(len(niveaux) - 1):
        dz = max(math.hypot(niveaux[a + 1][0] - niveaux[a][0], niveaux[a + 1][1] - niveaux[a][1]) * m, .01); o = 0.0 if a == 0 or fins[a] == fins[a - 1] else 40.0 * a; q0, dec = 0.0, 0.0
        for i in range(k):
            j = (i + 1) % k
            if Pr[i + 1] - q0 > coupe and i: q0 = Pr[i]; dec += 60.0
            u0, u1 = o + dec + Pr[i] - q0, o + dec + Pr[i + 1] - q0; F.append((a * k + i, a * k + j, (a + 1) * k + j, (a + 1) * k + i)); U.append([(u0, h), (u1, h), (u1, h + dz), (u0, h + dz)]); X.append(fins[a])
        h += dz
    for q, a, f in ((bouts[0], 0, fins[0]), (bouts[1], len(niveaux) - 1, fins[-1])):
        if q: I = [a * k + i for i in range(k)]; I = I if a else I[::-1]; F.append(tuple(I)); U.append([(600 + (V[t][0] if a else -V[t][0]) + (30 if a else 0), V[t][1]) for t in I]); X.append(f)
    p = Piece().ajoute(V, F, U, X); return p if M is None else p.T(M)


def bo(x0, x1, y0, y1, z0, z1, fin, c=0.0, M=None):
    """pavé ; c : chanfrein de toutes les arêtes (44 triangles au lieu de 12)"""
    lo, hi = np.array([min(x0, x1), min(y0, y1), min(z0, z1)]) * m, np.array([max(x0, x1), max(y0, y1), max(z0, z1)]) * m; c = min(c * m, .4 * float((hi - lo).min())); V, F, U = [], [], []; R2 = math.sqrt(2) * c; id_ = {}

    def som(k, sg):
        q = (k, *sg) if c else sg
        if q not in id_: id_[q] = len(V); V.append([(hi[i] if sg[i] > 0 else lo[i]) - (sg[i] * c if i != k else 0) for i in range(3)])
        return id_[q]

    def uv(k, sg, k2, d):
        i, j = [(1, 2), (2, 0), (0, 1)][k]; q = [(hi[t] if sg[t] > 0 else lo[t]) - sg[t] * c for t in (i, j)]
        if k2 == i: q[0] += sg[i] * R2
        if k2 == j: q[1] += sg[j] * R2
        return ((q[0] if sg[k] > 0 else -q[0]) + d, q[1])

    def face(q, u):
        P = np.array([V[i] for i in q]); n = np.cross(P[1] - P[0], P[2] - P[0])
        if n @ (P.mean(0) - (lo + hi) / 2) < 0: q, u = q[::-1], u[::-1]
        F.append(tuple(q)); U.append(u)
    for k in range(3):
        i, j = [(1, 2), (2, 0), (0, 1)][k]
        for s in (1, -1):
            d = 60.0 * k + 30 * s; S = []
            for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)): g = [0, 0, 0]; g[k], g[i], g[j] = s, a, b; S.append(tuple(g))
            face([som(k, g) for g in S], [uv(k, g, k, d) for g in S])
            if not c: continue
            for a in range(4):
                g, h = S[a], S[(a + 1) % 4]; w = j if a in (0, 2) else i
                if k == 2 or (k == 0 and w == 1): face([som(k, g), som(k, h), som(w, h), som(w, g)], [uv(k, g, k, d), uv(k, h, k, d), uv(k, h, w, d), uv(k, g, w, d)])
                if k == 2: face([som(2, g), som(0, g), som(1, g)], [uv(2, g, 2, d), uv(2, g, 0, d), uv(2, g, 1, d)])
    p = Piece().ajoute(V, F, U, fin); return p if M is None else p.T(M)


def tb(P, r, n, fin, R=None, pas=22.0, **k):
    """tube rigide coudé (rayon R en mm) le long de points en mm"""
    Q = coude(np.asarray(P, float) * m, R * m if np.isscalar(R) else ([q * m for q in R] if R is not None else 3 * r * m), pas); return balaye(Q, r * m, n, fin, **k)


def fil(P, r, n, fin, ang=20.0, lmax=5.0, **k):
    """câble ou durite souple : courbe lisse par les points P (mm), un anneau chaque fois qu'elle a tourné de ang degrés"""
    return balaye(allege(souple(np.asarray(P, float) * m, .08), ang, lmax), r * m, n, fin, **k)


def peau(R, fins, bouts=(True, True), M=None, coupe=9.0):
    """volume tendu sur des anneaux de même nombre de points ((k, 3) en mm) ; anneaux parcourus dans le sens direct vu du côté où l'on va"""
    R = [np.asarray(q, float) for q in R]; k = len(R[0]); n = len(R); fins = [fins] * (n - 1) if isinstance(fins, str) else list(fins) + [fins[-1]] * (n - 1 - len(fins)); L = np.max([np.linalg.norm(np.roll(q, -1, 0) - q, axis=1) for q in R], 0); Pr = np.r_[0, np.cumsum(L)] * m; F, U, X = [], [], []; h = 0.0
    for a in range(n - 1):
        dz = max(float(np.linalg.norm(R[a + 1] - R[a], axis=1).mean()) * m, .01); o = 40.0 * a if a and fins[a] != fins[a - 1] else 0.0; q0 = dec = 0.0
        for i in range(k):
            j = (i + 1) % k
            if Pr[i + 1] - q0 > coupe and i: q0 = Pr[i]; dec += 60.0
            u0, u1 = o + dec + Pr[i] - q0, o + dec + Pr[i + 1] - q0; F.append((a * k + i, a * k + j, (a + 1) * k + j, (a + 1) * k + i)); U.append([(u0, h), (u1, h), (u1, h + dz), (u0, h + dz)]); X.append(fins[a])
        h += dz
    for q, a, f in ((bouts[0], 0, fins[0]), (bouts[1], n - 1, fins[-1])):
        if not q: continue
        P = R[a]; e = P[1] - P[0]; N = sum(np.cross(P[i] - P[0], P[i + 1] - P[0]) for i in range(1, k - 1)); N = N / np.linalg.norm(N); e = e - N * (e @ N); e /= np.linalg.norm(e); w = np.cross(N, e); I = list(range(a * k, a * k + k)); s = 1 if a else -1; F.append(tuple(I if a else I[::-1])); uv = [(700 + (40 if a else 0) + s * float((p - P[0]) @ e) * m, float((p - P[0]) @ w) * m) for p in P]; U.append(uv if a else uv[::-1]); X.append(f)
    p = Piece().ajoute(np.concatenate(R) * m, F, U, X); return p if M is None else p.T(M)


def cd(C_): return [(z, y) for z, y in C_]                                        # contour (z, y) pour FD
def cg(C_): return [(-z, y) for z, y in C_][::-1]                                 # contour (z, y) pour FG
def ch(C_): return [(x, -z) for x, z in C_][::-1]                                 # contour (x, z) pour FH


