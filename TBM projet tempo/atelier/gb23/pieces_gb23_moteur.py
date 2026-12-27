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


# ================================================================== visserie
def v_creuse(d, fin=VIS, n=8, h=.62):
    """vis à tête cylindrique et empreinte creuse ; dessous ouvert, posé sur la pièce"""
    return rv([(0, .92 * d), (h * d, .92 * d), (h * d, .46 * d), (.24 * d, 0)], n, fin, seuil=20)


def v_hex(d, fin=VIS, h=.65): return rv([(0, .95 * d), (h * d, .95 * d), (h * d, 0)], 6, fin, seuil=20)      # tête six pans


def v_bride(d, fin=VIS, tige=0.0):
    """écrou ou vis six pans à embase ; tige : bout de goujon qui dépasse"""
    p = rv([(0, 1.15 * d), (.26 * d, .82 * d)], 8, fin, seuil=60) + rv([(.14 * d, .92 * d), (.82 * d, .92 * d), (.82 * d, .42 * d if tige else 0)], 6, fin, seuil=20)
    return p + (rv([(.8 * d, .46 * d), (.84 * d + tige, .46 * d), (.84 * d + tige, 0)], 6, fin, seuil=20) if tige else Piece())


def pose(p, L):
    """L : [(point mm, direction)]"""
    return somme([p.T(rp(a, b)) for a, b in L])


AVANT, ARRIERE, HAUT, BAS, GAUCHE, DROITE = (0, 0, 1), (0, 0, -1), (0, 1, 0), (0, -1, 0), (1, 0, 0), (-1, 0, 0)


# ================================================================== 1. carter
def carter():
    """carter d'aluminium moulé : silhouette de la vue arrière du plan coté, couvercle de distribution, semelle, nervures"""
    S = [(-107, 14), (-108, 45), (-120, 62), (-139, 78), (-143, 100), (-143, 204), (-137, 216), (-114, 239), (-60, 241), (-18, 238), (10, 234), (36, 222), (62, 212), (73, 190), (92, 166), (112, 151), (127, 142), (127, 76), (119, 58), (108, 44), (106, 14)]
    p = an(adouci(S, [0, 0, 8, 10, 8, 10, 8, 12, 0, 0, 10, 0, 12, 14, 14, 8, 8, 10, 8, 0, 0], 50), [(2.4, -58), (0, -55.6), (0, 74)], ALU)
    R = [(-104, 6), (-107, 46), (-122, 62), (-134, 76), (-139, 100), (-139, 200), (-134, 214), (-113, 234), (-60, 237), (-20, 233), (8, 229), (34, 219), (60, 206), (71, 184), (92, 160), (122, 140), (124, 78), (112, 60), (103, 44), (102, 6)]
    p = p + an(adouci(R, [0, 0, 8, 8, 8, 8, 8, 10, 0, 0, 10, 0, 10, 14, 14, 8, 8, 8, 0, 0], 50), [(3.5, -93), (0, -89.5), (0, -61), (1.8, -59.8), (1.8, -57)], ALU, bouts=(True, False))      # couvercle, joint en creux
    p = p + bl(rect(260, 139.4, 7, 0, -2.7, 45), 0, 20, 2.2, ALU, M=FH)                                                                                       # semelle
    for s in (-1, 1):
        for z in (-43, 47): p = p + rv([(18, 15.5), (24.6, 14), (24.6, 0)], 12, ALU, rp((s * 120, 0, z), HAUT), seuil=60)
    # côté gauche : nervures du bas, platine à fente, petites nervures du haut (photo de trois quarts)
    N = [(106, 19), (128, 19), (128, 26), (117, 60), (126, 80), (106, 80)]
    for z in (-34, 22, 58): p = p + ex(N, z - 4, z + 4, ALU)
    p = p + bl(cg(rect(64, 30, 4, 36, 112, 45)), 124, 133, 1.6, ALU, M=FG) + bl(cg(rect(44, 7, 3.4, 36, 113, 45)), 132, 133.4, .4, "noir_mat", M=FG)
    for i in range(6): p = p + bo(118, 129.5, 128, 147, 8 + 11 * i, 11.5 + 11 * i, ALU)
    # côté droit : bossage de la pompe d'alimentation condamnée, nervures
    p = p + bl(cd(adouci([(-16, 148), (33, 148), (33, 180), (24, 184), (20, 194), (6, 194), (2, 184), (-16, 180)], [4, 4, 4, 0, 5, 5, 0, 4], 45)), 138, 150, 1.8, ALU, M=FD) + bl(cd(rect(38, 19, 5, 9, 164, 45)), 149, 151.5, .8, NOIR, M=FD)
    N = [(-106, 19), (-106, 72), (-137, 80), (-119, 58), (-129, 26), (-129, 19)]
    for z in (-34, 22, 58): p = p + ex(N, z - 4, z + 4, ALU)
    return p


def bouchons_carter():
    """bouchons de vidange (un par côté), jauge d'huile jaune"""
    p = Piece(); v = rv([(-1, 9.8), (7.4, 9.8), (7.4, 0)], 6, "gb_zingue", seuil=20)
    for s in (-1, 1): p = p + v.T(rp((s * 129.6, 14.8, -1.3), (s, 0, 0)))
    M = rp((-138, 119, -76.7), DROITE); return p + rv([(-1, 13.6), (3.4, 13.6), (3.4, 11.4), (14.4, 10.4), (14.4, 0)], 14, "gb_jaune", M, seuil=50) + bo(-3, 3, -10.5, 10.5, 13.5, 20, "gb_jaune", 1.2, M)


# ================================================================== 2. volute et lanceur
VOL = [(110, 232), (121, 215), (127, 190), (128.6, 160), (128.4, 134), (126, 112), (118, 83), (102, 50), (80, 30), (56, 16), (28, 7), (0, 3.5), (-26, 6), (-52, 14), (-80, 27.5), (-106, 46), (-124, 64), (-138, 84), (-149, 110), (-155, 138), (-156, 162), (-153, 186), (-147, 212), (-137, 232), (-124, 244), (-90, 247), (-40, 248), (30, 247), (84, 244)]


def volute():
    """coquille du ventilateur : escargot qui s'élargit dans le sens de rotation, lobe du démarreur en haut à gauche, bride basse et oreille"""
    n = 36; r = 100.5; t = [(r * math.cos(2 * PI * i / n), AX + r * math.sin(2 * PI * i / n)) for i in range(n)]; D_ = rentre(VOL, 13); k = len(D_)
    p = an(VOL, [(2.5, 75.5), (0, 78), (0, 114), (4.5, 122), (13, 126.6)], NOIR, bouts=(True, False)); q = ex(D_, 0, 1, NOIR, [t]); g = [i for i, f in enumerate(q.f) if all(j < k + n for j in f)]
    f = Piece(); f.v = q.v.copy(); f.v[:, 2] = 126.6 * m; f.f = [q.f[i] for i in g]; f.uv = [q.uv[i] for i in g]; f.m = [NOIR] * len(g); p = p + B.propre(f)                      # face avant, percée du puits du ventilateur
    p = p + rv([(126.6, r), (78, r)], n, "noir_mat", tra(0, AX * m, 0))
    L = [(96, 250), (101, 160), (124, 132), (130, 134), (143, 159), (155, 184), (158.4, 202), (154, 222), (143, 238), (128, 248), (112, 252)]
    p = p + an(L, [(2, 74), (0, 76), (0, 115), (1.2, 116.2), (4.4, 116.2), (5.6, 103)], NOIR) + rv([(101, 20), (108.4, 19), (110.6, 15.5), (110.6, 0)], 14, NOIR, tra(DEM[0] * m, DEM[1] * m, 0), seuil=50)
    return p + bl(adouci([(-107, 1.5), (85.5, 1.5), (85.5, 30), (74, 44), (-96, 44), (-107, 30)], [9, 9, 0, 0, 0, 0], 30), 74.4, 79.4, 1.0, NOIR) + bl(enveloppe([(-155.5, 199.7, 10.5), (-141, 186, 13), (-138, 214, 12)], 9), 74.4, 79.6, 1.0, NOIR)


TROIS = [90, 67, 113.6, 157.7, 23.3, 0, -23.3, -67, -90, -113.6]                  # centres des dix groupes de cinq fentes, relevés sur la vue de face du plan coté
DEMI = 9.5


def _cone(r): return 131.0 + (103.6 - r) * 60.0 / 30.6                            # cône de la grille : z en fonction du rayon


def lanceur():
    """capot du lanceur : anneau à double lèvre, cône percé de dix groupes de cinq fentes (vrais trous), disque avant avec sa barre et ses deux bras en relief"""
    g = sorted([a % 360 for a in TROIS]); th = []; genre = []
    for i, a in enumerate(g):
        b = g[(i + 1) % 10] + (360 if i == 9 else 0); th += [a - DEMI, a]; genre += [1, 1]; l = b - a - 2 * DEMI; k = max(1, round(l / 9.0)); th += [a + DEMI + l * j / k for j in range(k)]; genre += [0] * k
    n = len(th); rr = [103.6]
    for r in (101.6, 97.0, 92.4, 87.8, 83.2): rr += [r, r - 3.1]
    rr += [76.0]; nr = len(rr); V = []; F, U, X = [], [], []; sa = 30.6 / math.hypot(30.6, 60.0); I = lambda j, i: (j % n) * nr + i
    for a in th: c, s = math.cos(a * PI / 180), math.sin(a * PI / 180); V += [(r * c * m, r * s * m, _cone(r) * m) for r in rr]
    lots = [int(3 * j / n) for j in range(n)]

    def uv(j, i, l): a = (th[j % n] + (360 if j >= n else 0)) * PI / 180 * sa; h = rr[i] / sa * m; return (h * math.cos(a) + 40 * l, h * math.sin(a) + 900)
    def tri(L_, l): F.append(tuple(I(j, i) for j, i in L_)); U.append([uv(j, i, l) for j, i in L_]); X.append(NOIR)
    for j in range(n):
        l = lots[j]; g0, g1 = genre[j - 1] == 1 or genre[j] == 1, genre[j] == 1 or genre[(j + 1) % n] == 1
        if genre[j] == 1:
            for i in range(0, nr - 1, 2): tri([(j, i), (j + 1, i), (j + 1, i + 1), (j, i + 1)], l)
        elif g0 and g1:
            for i in range(nr - 1): tri([(j, i), (j + 1, i), (j + 1, i + 1), (j, i + 1)], l)
        elif g0 or g1:                                                            # fentes d'un seul côté : éventail
            a, b = (j, j + 1) if g0 else (j + 1, j); h = nr // 2
            for i in range(nr - 1): q = [(a, i), (b, 0) if i < h else (b, nr - 1), (a, i + 1)]; tri(q if g0 else q[::-1], l)
            q = [(a, h), (b, 0), (b, nr - 1)]; tri(q if g0 else q[::-1], l)
        else: tri([(j, 0), (j + 1, 0), (j + 1, nr - 1), (j, nr - 1)], l)
    # tranche des fentes, 2,4 mm de tôle : celle du grand rayon, la seule qui regarde vers l'avant
    nx = np.array([60.0, 30.6]) / math.hypot(60.0, 30.6); o = len(V); W = []; e = 2.4 * m; k = 0
    for a in th: c, s = math.cos(a * PI / 180), math.sin(a * PI / 180); W += [((r - 2.4 * nx[0]) * c * m, (r - 2.4 * nx[0]) * s * m, (_cone(r) - 2.4 * nx[1]) * m) for r in rr]
    for j in range(n):
        if genre[j] != 1: continue
        for i in range(1, nr - 1, 2):
            for A, B_ in [(I(j, i), I(j + 1, i))]:
                w = math.dist(V[A], V[B_]); F.append((A, B_, B_ + o, A + o)); k += 1; U.append([(1200, 3 * (k % 4)), (1200 + w, 3 * (k % 4)), (1200 + w, 3 * (k % 4) + e), (1200, 3 * (k % 4) + e)]); X.append(NOIR)
    p = B.propre(garde_sens(Piece().ajoute(V + W, F, U, X)))
    p = p + rv([(125.8, 113.4), (129.6, 109.4), (133.4, 107), (131.0, 102.0)], 36, NOIR, seuil=80) + rv([(_cone(76.6), 76.6), (190.6, 72.6), (194.0, 65.0), (194.0, 0)], 36, NOIR, seuil=70)      # anneau à double lèvre ; disque avant
    p = p + rv([(128, 58), (186, 58), (186, 0)], 10, "noir_mat")                                      # tambour intérieur : arrête le regard dans le cône
    # barre et bras en relief sur le disque (coordonnées tournées de 45 degrés : u le long de la barre, v vers le bas à droite)
    R = 69.6; b = 18.4; fr = lambda v: math.sqrt(R * R - v * v); r2 = math.sqrt(.5); tourne = lambda u, v: (r2 * u + r2 * v, r2 * u - r2 * v)
    E_ = [(-fr(b), -b), (fr(b), -b), (R, 0), (fr(b), b), (19, b), (16, b + 3), (16, fr(16)), (7, fr(7)), (7, b + 4), (3, b), (-12, b), (-16, b + 4), (-16, fr(16)), (-30, fr(30)), (-30, b + 4), (-34, b), (-fr(b), b), (-R, 0)]
    p = p + an([tourne(u, v) for u, v in E_], [(0, 193.8), (0, 196.0), (1.5, 197.8)], NOIR, bouts=(False, True))
    prof = [(66.0, 197.3), (74.8, 192.5), (78.4, 184.8), None]; bas = [(66.0, 192.5), (71.5, 188.5), (75.4, 182.6), None]      # dessus et pied du prolongement : (rayon, z) ; il descend sur le cône et s'y fond aux creux des vis
    for d, e, Wq, fin_ in (((1, 0), (0, 1), (-b, 0, b), 97.5), ((-1, 0), (0, 1), (-b, 0, b), 97.5), ((0, 1), (1, 0), (7, 16), 101.0), ((0, 1), (1, 0), (-30, -16), 101.0)):
        def pt(q, rz): t = math.sqrt(max(rz[0] ** 2 - q * q, 1.0)); return (*tourne(d[0] * t + e[0] * q, d[1] * t + e[1] * q), rz[1])
        K = []; f = []; c = len(Wq); n_ = c + 2; pr = prof[:3] + [(fin_ + .9, _cone(fin_) + .45), (fin_ + 1.2, _cone(fin_) - 2.4)]; pi_ = bas[:3] + [(fin_ - 1.4, _cone(fin_ - 1.4) - 1.8)] * 2
        for i in range(5): K += [pt(Wq[0], pi_[i])] + [pt(q, pr[i]) for q in Wq] + [pt(Wq[-1], pi_[i])]
        for i in range(4): f += [(n_ * i + j, n_ * i + j + 1, n_ * (i + 1) + j + 1, n_ * (i + 1) + j) for j in (range(n_ - 1) if i < 3 else range(1, c))]
        K = np.array(K) * m; w = np.cross(K[f[1][1]] - K[f[1][0]], K[f[1][2]] - K[f[1][0]])
        if w[2] < 0: f = [q[::-1] for q in f]
        p = p + Piece().ajoute(K, f, [[(1300 + 4 * i + (g in (1, 2)) * math.dist(K[q[0]], K[q[1]]), (g > 1) * math.dist(K[q[1]], K[q[2]])) for g in range(4)] for i, q in enumerate(f)], NOIR)
    p = p + bl([(-118, -4), (-86, 6), (-79, 24), (-96, 30), (-116, 20)], 128, 158, 3.0, NOIR)          # guide de corde : bossage du côté droit
    return garde_sens(p.T(tra(0, AX * m, 0)))


def ventilateur():
    """volant à aubes, vu à travers les fentes"""
    p = rv([(110.9, 98), (110.9, 60), (120, 50), (120, 0)], 20, ALU); n = 18
    for i in range(n):
        t = 2 * PI * i / n; L = [np.array([r * math.cos(t + d), r * math.sin(t + d)]) for r, d in ((61, 0.0), (97.0, .16))]; u = (L[1] - L[0]) / np.linalg.norm(L[1] - L[0]) * 1.3; w = np.array([u[1], -u[0]]); q = [tuple(L[0] + w), tuple(L[1] + w), tuple(L[1] - w), tuple(L[0] - w)]
        p = p + an(q, [(0, 110.6), (0, 124.5)], ALU, bouts=(False, True))
    return garde_sens(p.T(tra(0, AX * m, 0)))


# ================================================================== 3. réservoir
def plan_capot(jeu):
    """faces intérieures du capot fermé, dans le repère du moteur, rentrées de jeu mm : pans et facettes de coin des deux côtés"""
    L = []
    for s in (1, -1):
        for a, b, c in ("ABD", "BID"):
            p = [np.array(G.C_CAPOT[q], float) * (s, 1, 1) - (0, G.MOTEUR["h_pieds"], G.MOTEUR["a"]) for q in (a, b, c)]; n = np.cross(p[1] - p[0], p[2] - p[0]); n /= np.linalg.norm(n); n = n if n @ (p[0] - np.array([0, 300, 0])) > 0 else -n; L.append(((p[0] - n * (G.CAPOT["ep"] + jeu)) * m, n))
    return L


def _champ_reservoir():
    """forme pleine du réservoir : profil de la vue de côté, bouts en dépouille, coins qui suivent le capot"""
    f = C.prisme(_c(adouci([(81, 257), (174, 257), (196.5, 290), (196.5, 386.5), (126, 436), (81, 436)], [5, 14, 26, 24, 30, 5], 15)), FD, -215 * m, 215 * m, .03); f = C.inter(f, C.plan(P3((182.4, 279, 0)), (.9983, .0587, 0)), C.plan(P3((-177, 362, 0)), (-.9984, .056, 0)), C.plan(P3((-179, 318, 0)), (-.891, -.453, 0)), r=1.0)
    for p, n in plan_capot(7.0): f = C.inter(f, C.plan(p, n), r=.9)
    return f


def _lance(f, O, D, t1=220.0):
    """point où le rayon O + t D (mm) sort du volume f ; O est dedans"""
    O, D = np.asarray(O, float), np.asarray(D, float); D = D / np.linalg.norm(D, axis=1, keepdims=True); a, b = np.zeros(len(O)), np.full(len(O), t1)
    for _ in range(34): c = (a + b) / 2; d = f((O + D * c[:, None]) * m) < 0; a, b = np.where(d, c, a), np.where(d, b, c)
    return O + D * a[:, None]


BOUT = [(116, 196.5), (131, 189), (145, 178), (158, 165), (169, 151), (177.5, 135), (182, 116)]; DOS = [98.0, 88.5, 82.0]      # colonnes au bout du réservoir, vues de dessus : directions (x, z) en éventail, puis trois colonnes à z constant jusqu'à la face arrière, plane
GORGE = (64.0, 66.8, 76.2, 79.0)                                                  # gorge verticale du joint de soudure
FIX_AV = [(-139.6, 268.4, 17.0), (88.7, 251.7, 18.0)]; FIX_AR = [(-59, 66, 429), (62, 92, 422)]      # fixations avant (x, y, rayon de la niche) ; goujons arrière (x, z, portée)


def bombe(p):
    """coupe chaque quadrilatère gauche selon la diagonale qui bombe vers l'extérieur"""
    F, U, X = [], [], []
    for f, u, k in zip(p.f, p.uv, p.m):
        if len(f) == 4: a, b, c, d = (np.asarray(p.v[i], float) for i in f); s = 0 if (d - a) @ np.cross(b - a, c - a) <= 0 else 1; T_ = [(s, s + 1, s + 2), (s + 2, (s + 3) % 4, s)]
        else: T_ = [range(len(f))]
        for t in T_: F.append(tuple(f[i % 4] for i in t) if len(f) == 4 else tuple(f)); U.append([u[i % 4] for i in t] if len(f) == 4 else u); X.append(k)
    q = Piece(); q.v, q.f, q.uv, q.m = p.v, F, U, X; return q


def reservoir():
    """réservoir de polyéthylène noir : grille régulière projetée sur la forme exacte, bandeau d'étiquette et gorge en creux, puis cuvette du bouchon, col, deux rigoles et niches des fixations"""
    f = _champ_reservoir(); col = [(x, 100, 0, 1) for x in (-100, *GORGE, 100)] + [(100, 112, x - 100, z - 112) for x, z in BOUT] + [(100, z, 1, 0) for z in DOS] + [(-100, z, -1, 0) for z in DOS[::-1]] + [(-100, 112, -(x * .975 - 100), z - 112) for x, z in BOUT[::-1]]; nc = len(col)
    haut = [(258.6, 0), (264, 0), (274, 0), (290, 0), (308.2, 0), (311.2, 1), (362.8, 1), (365.8, 0), (386, 0), (396, 0), (408, 0), (420, 0), (429, 0), (434.4, 0)]; R = []
    for y, b in haut:
        O = np.array([(c[0], y, c[1]) for c in col], float); D = np.array([(c[2], 0, c[3]) for c in col], float); d = np.array([3.2 if j in (2, 3) else 3.4 if b and (j < 2 or j >= 18) else 0.0 for j in range(nc)]); d = d * (y < 432); P = _lance(f, O, D)
        for v in sorted(set(d) - {0.0}): k = d == v; P[k] = _lance(C.gonfle(f, -v * m), O[k], D[k])
        R.append(P)
    u = lambda P, e, y: np.stack([P[:, 0], np.full(nc, y), P[:, 2]], 1) - e * np.array([(c[2], 0, c[3]) for c in col]) / np.linalg.norm([(c[2], 0, c[3]) for c in col], axis=1)[:, None]
    R = [u(R[0], 5.0, 257.0)] + R + [u(R[-1], 5.0, 436.0)]; o = objet(bombe(peau(R, PLAST)).T(ME), "MOT_RESERVOIR"); Y = tra(0, 0, 134 * m) @ FH; t = lambda p: objet(p.T(ME), "outil")
    cap = lambda a, b, r: rv([(-r, 0), (-.7 * r, .72 * r), (0, r), (math.dist(a, b), r), (math.dist(a, b) + .7 * r, .72 * r), (math.dist(a, b) + r, 0)], 10, PLAST, rp(a, np.array(b, float) - a))
    moins = [t(rv([(420.5, 0), (420.5, 41), (422, 44.5), (426, 46.5), (441, 53), (441, 0)], 28, PLAST, Y))] + [t(cap((s * 35, 425.5, 141), (s * 35, 406.5, 172), 5.2)) for s in (-1, 1)] + [t(rv([(133, 0), (133, r), (240, r), (240, 0)], 20, PLAST, tra(x * m, y * m, 0))) for x, y, r in FIX_AV] + [t(ex(ch(rect(33, 40, 9, 62, 88, 30)), 418, 445, PLAST, M=FH))]
    from geo import booleen, jette, nettoie
    booleen(o, moins); jette(*moins); col_ = t(rv([(396, 0), (396, 29.5), (419, 29), (423.5, 27), (424.5, 24), (424.5, 0)], 24, PLAST, Y)); booleen(o, [col_], "UNION"); jette(col_); nettoie(o, .4)
    import bpy, bmesh
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.triangulate(bm, faces=bm.faces, quad_method="BEAUTY", ngon_method="BEAUTY"); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); W = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0.0]]); C._depliage(o, C.DIRECTIONS @ W.T); o.data.set_sharp_from_angle(angle=math.radians(48)); return o


def pattes_reservoir():
    """bossage de la fixation avant gauche, patte arrière droite, rondelles de caoutchouc des goujons"""
    x, y, r = FIX_AV[1]; p = rv([(98, 15.5), (132.6, 15.5), (133.6, 14.5), (133.6, 0)], 16, PLAST, tra(x * m, y * m, 0))
    x, z, _ = FIX_AR[0]; p = p + bl(ch([(x - 16, z + 24), (x - 16, z - 4), (x - 9, z - 12.5), (x + 2, z - 12.5), (x + 14, z - 3), (x + 18, z + 24)]), 418, 425.6, 1.4, PLAST, M=FH)
    for x, z, y in FIX_AR: p = p + rv([(y - 4, 12.4), (y, 12.4), (y, 0)], 10, "caoutchouc_noir", rp((x, 0, z), HAUT))
    return p + somme([rv([(133, 14), (136, 14), (136, 0)], 12, "caoutchouc_noir", tra(x * m, y * m, 0)) for x, y, _ in FIX_AV])


def bouchon():
    """bouchon du réservoir : quatre groupes de crans, bandes striées du dessus"""
    R = 33; Q = []
    for g in range(4):
        a = 90 * g + 45
        for i in range(4): t = a - 15 + 10 * i; Q += [(R * math.cos(math.radians(t)), R * math.sin(math.radians(t))), (31.0 * math.cos(math.radians(t + 5)), 31.0 * math.sin(math.radians(t + 5)))]
        for i in range(1, 4): t = a + 21 + 12 * i; Q.append((32.4 * math.cos(math.radians(t)), 32.4 * math.sin(math.radians(t))))
    M = tra(0, 0, 134 * m) @ FH @ rot("Z", 28); p = an(Q, [(0, 428), (0, 443.4), (2.0, 445.5)], PLAST, M, bouts=(False, True)) + rv([(420, 26.4), (424.6, 26), (424.6, 24), (429, 24)], 16, PLAST, M)
    for s in (-1, 1):
        for i in range(4): p = p + bo(-8.2 + 4.8 * i, -6.2 + 4.8 * i, s * 11, s * 28.6, 445, 446.3, PLAST, 0, M)
    return p + bo(-8, 8, -8, 8, 445, 446, PLAST, 0, M)


# ================================================================== 4. poignée du lanceur
def poignee():
    """poignée en T, col et corde, guide à collerette"""
    r2 = math.sqrt(.5); M = _M((r2, r2, 0), (-r2, r2, 0), (0, 0, 1)); M[:3, 3] = P3((-130.7, 176.3, 170)); p = an(rect(80, 21, 7.5, 0, 0, 45), [(4, 0), (0, 4), (0, 20), (4, 24)], PLAST, M)
    p = p + an([(-12, -8), (-6.5, -34), (6.5, -34), (12, -8)], [(2.5, 3), (0, 6), (0, 18), (2.5, 21)], PLAST, M)
    for s in (-1, 1): p = p + somme([bo(s * 20 - 9 + 7 * i, s * 20 - 5.5 + 7 * i, -6.5, 6.5, 23.6, 24.9, PLAST, 0, M) for i in range(3)])
    a = np.array((-130.7, 176.3, 182.0)) + np.array((r2, -r2, 0)) * 32; g = np.array((-93.5, 140, 168.0)); d = (a - g) / np.linalg.norm(a - g)
    return p + tb([a, g + d * 4], 2.6, 6, "cable_blanc") + rv([(-14, 9), (0, 8), (3, 9.4), (6, 8.4), (6, 3.0)], 12, NOIR, rp(g, d), seuil=60)


# ================================================================== 5. filtre à air, pot, culbuteurs, cylindre
def filtre_air():
    """boîtier de filtre à air : embase d'aluminium, couvercle grenu à molette dont l'arête haute suit le pan du capot, prise d'air basse"""
    c = lambda y0, y1, r, d=0.0: cd(rect(168 - 2 * d, y1 - y0, r, -9, (y0 + y1) / 2, 30))
    p = an(c(249.5, 438, 13), [(4, 76), (4, 98), (0, 99.5), (0, 107)], ALU, FD); R = []
    for x, haut, d in ((106.6, 435.4, 1), (143.0, 435.4, 1), (157.5, 421.0, 1), (170.0, 408.5, 2.5), (176.0, 398.0, 6), (178.0, 390.0, 11)): R.append([(-x, y, z) for z, y in rect(168 - 2 * d, haut - 309 - (d - 1), 13, -9, (haut + 309 + (d - 1)) / 2, 30)])
    p = p + peau(R, PLAST, bouts=(False, True))
    q = [v for v in c(251, 311, 9, 1) if not (v[0] > 50 and v[1] < 270)]; i = next(k for k in range(len(q)) if q[k][0] > 50); q[i:i] = [(43, 251), (43, 270.4), (74, 270.4)]      # coin bas avant échancré : le filtre à gazole s'y loge (le plan le montre devant le boîtier)
    p = p + an(q, [(0, 106.6), (0, 177), (3, 181.4)], PLAST, FD, bouts=(False, True)) + an(cd(rect(40.4, 55, 5, 9.4, 281, 45)), [(0, 180.8), (0, 184), (1.6, 185.4)], PLAST, FD, bouts=(False, True))
    for z in (-60, 40): p = p + bo(-99, -80, 436, 440.6, z - 11, z + 11, ALU)
    M = rp((-176.6, 370.0, -5.4), DROITE); return p + rv([(0, 27), (3.6, 25.4), (3.6, 21.5), (9.4, 20.0), (9.4, 0)], 16, PLAST, M, seuil=50) + an([(-3, -17), (3, -17), (6.5, 0), (3, 17), (-3, 17), (-6.5, 0)], [(0, 9), (0, 12), (1, 12.9)], PLAST, M, bouts=(False, True))


SORTIE = (.5505, -.8348, 0.0); BOUT_POT = np.array((165.6, 259.6, -25.0))         # sortie du pot : 33,4 degrés de la verticale, vers le bas et l'extérieur (vue arrière du plan)


def pot():
    """protège-pot en deux coquilles d'acier embouti laqué : trois joncs qui descendent sur le flanc, deux rangées d'alvéoles sur le dessus, couture sertie, collecteur, équerre arrière et sortie Ø 32"""
    c = np.array((123.3, 379.0)); q = lambda a, r=54.0: tuple(c + r * np.array((math.cos(math.radians(a)), math.sin(math.radians(a)))))
    S = [(67, 259), (72, 252), (158, 252), (174, 258), (184, 274), (179.4, 380), q(29), q(33), q(48), q(64), q(68), (117, 435), (114, 435), (82, 435), (79, 435), (71, 435), (67, 430)]; N_ = {7: 33, 8: 48, 9: 64}; joncs = {3: (.6, -.8), 4: (1, 0), 5: (1, 0), 6: (.87, .48)}; S0 = np.array(S, float); cen = np.array((123.0, 343.0)); R = []

    def anneau_(z, creux=0.0, jonc=0.0, s=1.0):
        Q = S0.copy()
        for i, a in N_.items(): Q[i] -= creux * np.array((math.cos(math.radians(a)), math.sin(math.radians(a))))
        for i in (12, 13): Q[i, 1] -= creux
        for i, d in joncs.items(): Q[i] += jonc * np.array(d)
        R.append(np.c_[cen + (Q - cen) * s, np.full(len(Q), z)])
    anneau_(-93, s=.89); anneau_(-90, s=.965); anneau_(-84)
    for i, z in enumerate((-60, -24, 12, 48)): a, b = (2.4 if i else 0.0), (2.4 if i < 3 else 0.0); anneau_(z - 13, jonc=a); anneau_(z - 9.5, 3.4); anneau_(z + 9.5, 3.4); anneau_(z + 13, jonc=b)
    anneau_(66); anneau_(72, s=.965); anneau_(75, s=.89); p = peau(R, NOIR)
    p = p + ex(cg(adouci([(-94.6, 250), (76.6, 250), (76.6, 437.4), (-94.6, 437.4)], 14, 45)), 130.4, 135.0, NOIR, M=FG) + bo(133.6, 157, 280.6, 405, -99.6, -91, NOIR, 1.4)                               # couture sertie ; équerre arrière
    k = [(67.5, 317.5), (11.5, 317.5), (.7, 327), (-10, 327.5), (-23.6, 337.7), (-29.8, 356.6), (-29.8, 380.9), (-23.6, 391.6), (-10, 396.2), (67.5, 396.2)]; p = p + an(k, [(3, -72), (0, -69), (0, -44)], NOIR, bouts=(True, False))
    return p + rv([(-6, 21), (4, 21), (8, 16), (23, 16), (23, 13.4)], 14, "acier_chaud", rp(BOUT_POT, SORTIE), seuil=40)


CULB = [(-81, -19), (-76, 23), (-56, 49), (-33, 58), (-5, 49), (16, 27), (18, -19), (-1, -46), (-21, -54), (-56, -48), (-76, -36)]; VIS_CULB = [(-46, 45), (13, 6), (-44, -49)]


def culbuteurs():
    """couvre-culbuteurs laqué noir, plaque triangulaire du reniflard, colonnes des trois vis"""
    p = an(adouci(ch(CULB), 9, 60), [(-1.8, 370), (-1.8, 374), (2.6, 376), (4.5, 430), (10, 435.4)], NOIR, FH, bouts=(False, True)); p = p + an(ch(enveloppe([(-67.8, 19, 11), (-66.4, -30, 11), (-28.8, 1.3, 14)], 10)), [(0, 428), (0, 439), (1.4, 440.6)], NOIR, FH, bouts=(False, True))
    for x, z in VIS_CULB: p = p + rv([(372, 10.5), (427.4, 9.4), (427.4, 0)], 10, NOIR, tra(x * m, 0, z * m) @ FH, seuil=50)
    return p


def bouchon_huile():
    M = tra(0, 0, 28.5 * m) @ FH @ rot("Z", 24); p = rv([(426, 14), (433.6, 14), (433.6, 16.6), (439.4, 16.4), (440.6, 14.6), (438, 12.6), (438, 0)], 16, "gb_orange", M, seuil=50)
    return p + an([(-13.8, -3.4), (13.8, -3.4), (13.8, 3.4), (-13.8, 3.4)], [(0, 437.4), (0, 442), (1.3, 443.2)], "gb_orange", M, bouts=(False, True))


def cylindre():
    """cylindre à ailettes, culasse d'aluminium et tôle de guidage d'air"""
    p = bo(-65, 24, 240, 349, -58, 60, NOIR) + bo(-74, 20, 348, 372, -52, 54, ALU) + bo(16, 66, 322, 402, -43, 62, ALU, 4)
    for i in range(9): p = p + bo(22, 68, 252 + 7.6 * i, 254.2 + 7.6 * i, -46, 58, ALU)
    p = p + bo(23.2, 58, 244, 324, -36, 48, "alu_coule")
    for y in (322, 292): p = p + bo(-64 if y > 300 else -52, 14, y, y + 9, -60.6, -57.5, NOIR)
    return p


# ================================================================== 6. gazole : pompe, porte-injecteur, tuyau haute pression, filtre, durites
INJ = (50.0, 8.0)                                                                 # axe du porte-injecteur (x, z)


BIAIS = np.array((-math.sqrt(.5), math.sqrt(.5), 0)); PIED_POMPE = np.array((-125.5, 227.5, 0.0)); BI = (9.3, 12.4)      # normale du pan coupé, pompe ; demi-écart des goujons du porte-injecteur (x, z)


def injection():
    """refoulement de la pompe sur le pan coupé du carter, tuyau d'acier haute pression, porte-injecteur tenu par sa bride losange, raccord d'arrivée du gazole"""
    M = rp(PIED_POMPE, BIAIS, (0, 0, 1)); p = ex(enveloppe([(0, 0, 13), (26, 0, 7), (-26, 0, 7)], 6), -1, 5, ALU, M=M) + rv([(4, 11.5), (10, 11.5), (10, 0)], 10, "gb_zingue", M) + rv([(9, 7.6), (16, 7.6), (16, 0)], 6, "gb_zingue", M, seuil=20)
    p = p + rv([(-1, 8.6), (5, 8.6), (5, 0)], 6, "gb_zingue", rp(PIED_POMPE + (4, 4, 45), BIAIS), seuil=20)
    x, z = INJ; M = tra(x * m, 0, z * m) @ FH; p = p + ex(enveloppe([(0, 0, 13), (BI[0], -BI[1], 8), (-BI[0], BI[1], 8)], 8), 404, 409, "gb_zingue", M=M) + rv([(400, 10), (418, 10), (418, 8), (427, 8), (427, 0)], 10, "acier_usine", M)
    d = np.array((-.93, 0, .37)); t = np.array((x, 413, z)) + d * 8; f = t + d * 9; p = p + rv([(0, 6.8), (10, 6.8), (10, 2.4)], 6, "gb_zingue", rp(t, d), seuil=20); e = PIED_POMPE + BIAIS * 15
    return p + balaye(coude(np.array([e, e + BIAIS * 7 + (0, 0, 3), (-117, 245.4, 22), (-71, 245.4, 67), (-71, 409, 67), (27.5, 410.5, 67), (27.5, 412.8, 17), f]) * m, [q * m for q in (4, 9, 12, 14, 14, 9)], 31), 2.6 * m, 5, "gb_zingue", bouts=False)


FILTRE = (-173.0, 242.0); EMBOUTS = [(-165.0, 252.5), (-173.0, 233.0)]            # axe du filtre à gazole ; embouts : vers la pompe, du réservoir
D_POMPE = [(-165, 252.5, 111), (-164.6, 252.5, 124), (-155, 249.5, 133.5), (-144, 245, 124), (-141, 243.5, 100), (-139.5, 242, 72), (-133, 238, 52), (-120, 232, 43)]
D_RESERVOIR = [(-173, 233, 111), (-173, 233, 127), (-162, 233.5, 143), (-140, 236.5, 151), (-112, 240.5, 153), (-72, 242.5, 152), (-50, 243.5, 152)]
D_RETOUR = [(24, 424, 83), (24, 424, 70), (25, 425, 50), (31, 425, 32), (45, 421.4, 15), (50, 420.2, 8)]


def filtre_gazole():
    """filtre à gazole translucide serti, bride et ses deux embouts"""
    M = tra(FILTRE[0] * m, FILTRE[1] * m, 0); p = rv([(48.5, 0), (48.5, 21), (51.5, 24.4), (75, 24.6), (76, 25.8), (79, 25.8), (80, 24.2), (107, 23.6), (110, 20.6), (110, 0)], 14, "teflon", M, seuil=50)
    for q in EMBOUTS: p = p + rv([(109, 5.4), (124, 5.0), (124, 0)], 8, "teflon", tra(q[0] * m, q[1] * m, 0))
    return p + rv([(86, 24.0), (86, 26.2), (96, 26.2), (96, 24.0)], 14, "gb_zingue", M) + bo(-160, -140, 226, 240, 84, 98, "gb_zingue")


def durites():
    """durites de gazole : réservoir vers filtre (gainée), filtre vers pompe, retour de l'injecteur vers le réservoir"""
    p = fil(D_POMPE, 5.6, 8, "caoutchouc_noir", 24) + fil(D_RESERVOIR, 6.0, 8, "caoutchouc_noir", 24) + fil(D_RETOUR, 5.4, 8, "caoutchouc_noir", 15)
    Q = souple(np.array(D_RESERVOIR, float) * m, .08); a, b = [int(np.argmin(np.abs(Q[:, 0] / m - v) + 9e9 * (Q[:, 2] / m < 140))) for v in (-122, -78)]; p = p + balaye(allege(Q[a:b + 1], 14, 3), 9.4 * m, 10, "caoutchouc_noir")
    return p + rv([(-4, 9), (6, 9), (8, 7.4), (34, 7.4)], 10, PLAST, rp((-56, 243.5, 152), (.90, .43, 0)))


def _collier(r, l=.26, fin="visserie"):
    """collier à vis tangente, 60 triangles"""
    k = revolution([(-l / 2, r - .01), (-l / 2, r + .035), (l / 2, r + .035), (l / 2, r - .01)], 8, fin); return k + bo((r - .01) / m, (r + .13) / m, -2.6, 2.6, -l * .55 / m, l * .55 / m, fin)


def colliers():
    p = Piece()
    for P, r, D in ((D_POMPE, 5.6, (10, -9)), (D_RESERVOIR, 6.0, (11, -21)), (D_RETOUR, 5.4, (-10,))):
        Q = souple(np.array(P, float) * m, .08)
        for d in D: a, t = B.au_long(Q, d * m); p = p + _collier(r * m).T(repere(a, t, (.3, 1, .1)))
    return p


# ================================================================== 7. commandes, démarreur, anneau
PLAQUE = [(-50, 148), (-28, 149), (-22, 138), (38, 138), (62, 139), (64, 131), (45, 116), (41, 104), (53, 94), (53, 68), (40, 65), (24, 57), (-24, 56), (-32, 64), (-49, 70), (-51, 90)]
STOP = (-163.0, 92.0)                                                             # axe de l'électro-aimant d'arrêt (x, y)


def commandes():
    """plaque des commandes : levier de régime, contre-levier, ressort, électro-aimant d'arrêt qui tire le levier par un câble court, vis de butée"""
    p = bl(cd(PLAQUE), 145, 148, .7, "gb_zingue", M=FD); v = (10.8, 101.5); p = p + ex(cd(enveloppe([(*v, 9), (27, 74, 6.5)], 8)), 150.4, 153.4, "gb_zingue", M=FD) + ex(cd(enveloppe([(*v, 7), (-20, 128, 5)], 8)), 154.6, 157.2, "gb_zingue", M=FD) + rv([(147, 5.4), (160, 5.4), (160, 0)], 8, "gb_zingue", tra(0, v[1] * m, v[0] * m) @ FD, seuil=30)
    M = rp((*STOP, -50), AVANT, HAUT); p = p + rv([(0, 0), (0, 13), (1.4, 14), (42, 14), (43.4, 12.6), (43.4, 5), (50, 5), (50, 0)], 12, "gb_sombre", M, seuil=50) + bo(-161, -146, 76, 108, -8.4, -5.8, "gb_zingue") + rv([(-9, 0), (-9, 6), (.4, 6.6)], 8, PLAST, M)
    p = p + tb([(*STOP, -1), (-163, 90, 12), (-160, 78, 24), (-156, 75.5, 27)], 1.7, 6, "acier_usine", R=[9, 6]) + v_hex(5, "cuivre", 1.4).T(rp((-153, 74, 27), DROITE)) + rv([(-13, 0), (-13, 4), (11, 4), (11, 0)], 6, "gb_zingue", rp((-152, 62, 40), HAUT), seuil=20)
    return p + tb([(-156, 128, -20), (-157, 133, -8), (-157, 139, 20), (-154, 140, 36)], 2.6, 6, "acier_usine", R=6)


DEM = (121.0, 197.0); SOL = (153.5, 158.0)                                        # axes du démarreur et de son solénoïde (x, y)
BORNE_B, BORNE_M = 147.0, 169.0                                                   # bornes du solénoïde : batterie en bas, moteur du démarreur en haut (y) ; bout des goujons à z -22


def demarreur():
    """démarreur électrique 24 V : nez dans le lobe de la volute, corps, flasque arrière et ses deux tirants, solénoïde à bornes de cuivre"""
    M, S = tra(DEM[0] * m, DEM[1] * m, 0), tra(SOL[0] * m, SOL[1] * m, 0)
    p = rv([(-64, 0), (-64, 10), (-60, 11.5), (-58, 27), (-53, 31.6), (-39, 31.6)], 18, ALU, M, seuil=40) + rv([(-39.2, 30), (-39.2, 32.4), (49, 32.4)], 18, NOIR, M) + rv([(49, 30), (49, 33.4), (62, 33.4), (66, 35), (76, 35)], 18, ALU, M, seuil=50)
    p = p + rv([(0, 14), (1.5, 19.4), (58, 19.4), (61, 17), (72, 15), (72, 0)], 13, "gb_zingue", S) + rv([(-7, 0), (-7, 14.6), (-5.6, 16.4), (2, 17)], 13, PLAST, S, seuil=40) + bo(118, 158, 150, 186, 60, 74, ALU, 3)
    for y in (BORNE_M, BORNE_B): p = p + rv([(-22, 0), (-22, 3.7), (-6, 3.9)], 8, "cuivre", tra(SOL[0] * m, y * m, 0)) + v_hex(6.6).T(rp((SOL[0], y, -8.8), ARRIERE))
    return p + ex(enveloppe([(SOL[0], BORNE_M, 6), (138, 176, 5)], 8), -9.0, -6.4, "cuivre") + pose(v_hex(4.4), [((DEM[0] + s * 21, DEM[1] + s * 17, -57), ARRIERE) for s in (-1, 1)])


def anneau():
    """anneau de levage de 4 mm, plié en équerre sur la culasse, dans le plan de la longueur du chariot : sur la photo du constructeur il paraît rond (28 pixels de large pour 32 mm, contre 18 dans l'autre sens) et ne dépasse pas du capot. Le plan coté du moteur nu le montre dans l'autre sens, à x 55 : compromis [E]"""
    c = (60.0, 438.5); x0, x1 = 38.0, 42.0; C_ = [(34.0, 401.0), (58.0, 401.0)] + [(c[0] + 15.5 * math.cos(t), c[1] + 15.5 * math.sin(t)) for t in np.linspace(-.55, PI + .10, 15)]; h = [(c[0] + 8 * math.cos(2 * PI * i / 14), c[1] + 8 * math.sin(2 * PI * i / 14)) for i in range(14)]
    return ex(cg(C_), x0, x1, "gb_zingue", [cg(h)], M=FG) + bo(24.0, 41.6, 401.2, 405.2, 34.0, 58.0, "gb_zingue") + v_hex(6.0).T(rp((31.0, 405.2, 46.0), HAUT))


# ================================================================== 8. visserie du moteur
def visserie():
    p = Piece(); r = 99.4; p = p + pose(v_creuse(6), [((r * math.cos(a), AX + r * math.sin(a), 133.4), AVANT) for a in (PI / 4, 3 * PI / 4, 5 * PI / 4, 7 * PI / 4)])
    p = p + pose(v_creuse(7), [((-93, 12.4, 79.2), AVANT), ((72.3, 12.4, 79.2), AVANT), ((-155.5, 199.7, 79.4), AVANT), ((136, 164, 103.0), AVANT)]) + pose(v_creuse(8), [((x, y, 136), AVANT) for x, y, _ in FIX_AV])
    p = p + pose(v_bride(8, tige=6), [((x, y, z), HAUT) for x, z, y in FIX_AR]) + pose(v_bride(8), [((x, 427.2, z), HAUT) for x, z in VIS_CULB]) + pose(v_creuse(5), [((-66.4, 440.4, -30), HAUT), ((-67.8, 440.4, 19), HAUT), ((-28.8, 440.4, 1.3), HAUT)])
    p = p + pose(v_hex(7), [((INJ[0] + s * BI[0], 409, INJ[1] + s * BI[1]), HAUT) for s in (-1, 1)]) + pose(v_hex(4.6, h=1.0), [((INJ[0] + s * BI[0], 413, INJ[1] + s * BI[1]), HAUT) for s in (-1, 1)]) + pose(v_hex(6), [((145.7, y, -99.4), ARRIERE) for y in (388, 296)] + [((-13.3, 381, -71.8), ARRIERE), ((15, 332.3, -71.8), ARRIERE)])
    p = p + pose(v_hex(8), [((x, y, -92.6), ARRIERE) for x, y in ((-73, 228), (-113, 221), (-130, 179), (-130, 140), (-120, 76), (115, 80), (113, 134))])
    p = p + pose(v_hex(5), [((-150, 188, 12.9), DROITE), ((-150, 154, -10), DROITE), ((-147.8, 140, -40), DROITE), ((-147.8, 132, 55), DROITE), ((-147.8, 62, 13), DROITE), ((-147.8, 80, -42), DROITE)])
    return p + pose(v_bride(10), [((s * 120, 24.6, z), HAUT) for s in (-1, 1) for z in (-43, 47)])


# ================================================================== 9. alternateur, cloche, boîtier : ici (x, h, a) en mm dans le repère du chariot
HA = G.ALTERNATEUR["h_axe"]; AXE_ALT = tra(0, HA * m, 0); AILE, GRIS, CUIV = "gb_alu_aillettes", "gb_gris", "cuivre"
BOITE = dict(x=(-104.0, 98.0), h=(140.0, 345.0), a=(-165.0, -103.4))             # mesuré sur la photo et le plan : la boîte grise est entre a -165 et -103, et non entre -207 et -165
FENTE = dict(a=(-142.0, -126.0), h=(190.0, 284.0))


def _profil_alternateur():
    """section du profilé d'aluminium (x, h - axe) : large facette claire, gorge du tirant, facette basse inclinée, ailettes fines en haut et en bas (photo du vrai chariot)"""
    D = [(44, -92), (44, -96), (92, -96), (92, -93), (62, -93), (62, -88.5), (94, -88.5), (94, -85.5), (68, -85.5), (68, -81), (95, -81), (95, -78), (84, -78), (95, -37), (89, -35), (89, -19), (97, -17), (97, 27), (87, 29), (87, 33), (96, 33), (96, 36), (84, 36), (84, 41), (94, 41), (94, 44), (79, 44), (77, 50), (91, 50), (91, 53), (73, 53), (60, 84), (60, 96), (57, 96), (55, 87), (45.5, 87), (43.5, 96), (40.5, 96), (38.5, 87), (30, 87), (28, 96), (25, 96), (23, 87)]
    return D + [(-x, y) for x, y in D[::-1]]


def _flasque(a0, a1, bouts):
    """flasque de fonderie carré à coins ronds"""
    return an(rect(197, 197, 36, 0, 0, 30), [(1.6, a0), (0, a0 + 1.6), (0, a1 - 1.6), (1.6, a1)], ALU, AXE_ALT, bouts=bouts)


def alternateur():
    """alternateur 400 Hz : profilé à ailettes, flasques et leurs quatre vis, plaque rivée, boîte à bornes sur le dessus, pied arrière"""
    p = an(_profil_alternateur(), [(0, -96), (0, 23)], AILE, AXE_ALT, bouts=(False, False)) + _flasque(-103, -94.6, (True, True)) + _flasque(21.6, 30, (True, True)) + somme([v_hex(5.4, h=.8).T(AXE_ALT @ rp((x, y, 30), AVANT)) for x in (-84, 84) for y in (-64, 64)])
    p = p + bo(-98.2, -96.8, 257, 293, -78, -14, "plaque_alu") + somme([rv([(0, 2), (.9, 1.4), (.9, 0)], 5, "alu_brut", rp((-98.2, h, a), DROITE)) for h in (260.4, 289.6) for a in (-74.6, -17.4)])      # plaque signalétique
    p = p + bo(-34, 46, 358, 377, -92, -20, "alu_coule") + bo(-36, 48, 376.8, 380.5, -94, -18, "alu_coule", 1.0) + pose(v_hex(3.6, h=.7), [((x, 380.4, a), HAUT) for x in (-31, 43) for a in (-89, -23)])
    return p + bo(-86, 86, 157, 162, -101, -68, ALU) + bo(-72, 72, 161.6, 180, -102.4, -95.2, ALU) + somme([ex(cd([(-95.6, 161.8), (-70, 161.8), (-95.6, 176)]), s * 58 - 3, s * 58 + 3, ALU, M=FD) for s in (-1, 1)])


def cloche():
    """couronne ajourée du ventilateur d'alternateur et cloche d'accouplement boulonnée sur le couvercle arrière du moteur"""
    n = 12; th = [30 * i + d for i in range(n) for d in (-10, 10)]; A = [30.0, 36.0, 57.0, 63.0]; r, r1 = 97.0, 88.0; V, F, U = [], [], []; N = 2 * n
    for q in (r, r1):
        for a in A: V += [(q * math.cos(math.radians(t)) * m, q * math.sin(math.radians(t)) * m, a * m) for t in th]
    for k in range(3):
        for j in range(N):
            if k == 1 and j % 2 == 0: continue                                    # ouïe
            i = (j + 1) % N; F.append((k * N + j, k * N + i, (k + 1) * N + i, (k + 1) * N + j)); u0, u1 = [(th[q % N] + 360 * (q // N)) * PI / 180 * r * m + 30 * (j // 8) for q in (j, j + 1)]; U.append([(u0, A[k] * m), (u1, A[k] * m), (u1, A[k + 1] * m), (u0, A[k + 1] * m)])
    o = 4 * N
    for j in range(0, N, 2):                                                      # tranches des ouïes
        a, b, c, d = N + j, N + j + 1, 2 * N + j + 1, 2 * N + j
        for s, (e, f) in enumerate(((b, a), (c, b), (d, c), (a, d))): w = math.dist(V[e], V[f]); F.append((f, e, e + o, f + o)); U.append([(100 + 3 * s, j * .4), (100 + 3 * s + w, j * .4), (100 + 3 * s + w, j * .4 + .27), (100 + 3 * s, j * .4 + .27)])
    for j in range(N):                                                            # face avant de la couronne, fermée jusqu'au tambour
        i = (j + 1) % N; F.append((3 * N + j, 3 * N + i, o + 3 * N + i, o + 3 * N + j)); u0, u1 = [(th[q % N] + 360 * (q // N)) * PI / 180 * r * m + 30 * (j // 8) for q in (j, j + 1)]; U.append([(u0, 63 * m), (u1, 63 * m), (u1, 72 * m), (u0, 72 * m)])
    p = B.propre(garde_sens(Piece().ajoute(V, F, U, ALU))) + rv([(31, 91.5), (62, 91.5)], 18, "noir_mat")
    p = p + rv([(62.5, 90), (103, 90), (107, 105), (118.7, 105), (118.7, 0)], 26, ALU, seuil=50)
    for i in range(6): p = p + bo(86, 102, -2.5, 2.5, 62, 106, ALU, 0, rot("Z", 60 * i))
    return garde_sens((p + somme([v_hex(8).T(tra(97.5 * math.cos(math.radians(60 * i + 30)) * m, 97.5 * math.sin(math.radians(60 * i + 30)) * m, 106.6 * m) @ rot("Y", 180)) for i in range(6)])).T(AXE_ALT))


def etoupe(p, d, r, n=8):
    """presse-étoupe : six pans et écrou à dôme ; hauteur 19 mm"""
    return rv([(0, r + 5.4), (7, r + 5.4), (7, r + 3.6)], 6, PLAST, rp(p, d), seuil=20) + rv([(6.6, r + 4.2), (15, r + 4.2), (19, r + .3)], n, PLAST, rp(p, d), seuil=60)


def boitier():
    """boîte grise à l'arrière de l'alternateur : sur la joue droite, fente verticale noire et sa barrette claire, deux vis ; couvercle arrière vissé"""
    (x0, x1), (h0, h1), (a0, a1) = BOITE["x"], BOITE["h"], BOITE["a"]; f = [(FENTE["a"][0], FENTE["h"][0]), (FENTE["a"][1], FENTE["h"][0]), (FENTE["a"][1], FENTE["h"][1]), (FENTE["a"][0], FENTE["h"][1])]; C_ = [(a0 + 3, h0), (a1 - 5, h0), (a1, h0 + 5), (a1, h1 - 5), (a1 - 5, h1), (a0 + 3, h1), (a0, h1 - 3), (a0, h0 + 3)]
    p = bl(cd(C_), 90, -x0, 2.4, GRIS, trous=[f], M=FD) + an(cd(C_), [(2.4, -x1), (0, 2.4 - x1), (0, 90.6)], GRIS, FD, bouts=(True, False)) + bo(-92.4, -91.4, f[0][1] - 2, f[2][1] + 2, f[0][0] - 2, f[1][0] + 2, "noir_mat")
    p = p + bo(-102.4, -91.8, f[0][1] + 3, f[2][1] - 3, -132.4, -128.4, "gb_zingue") + pose(v_hex(7), [((x0, h, -134), DROITE) for h in (311, 163)])
    p = p + bl([(-x, h) for x, h in ((-94, 150), (88, 150), (88, 335), (-94, 335))][::-1], -.6, 2.4, .8, GRIS, M=tra(0, 0, a0 * m) @ FAR) + pose(v_creuse(4, n=6), [((x, h, a0 - 2.3), ARRIERE) for x in (-88, 82) for h in (157, 270)])
    # coude orientable d'où part la gaine du courant alternatif
    q = (-82.0, h1, -134.0); return p + rv([(0, 17), (7, 17), (7, 11.6)], 6, PLAST, rp(q, HAUT), seuil=20) + balaye(coude(np.array([q, (-82, h1 + 28, -134), (-107, h1 + 28, -134)]) * m, 15 * m, 23), 13.0 * m, 10, PLAST, bouts=False) + rv([(0, 13), (0, 15.4), (9, 15.4), (12, 11)], 10, PLAST, rp((-104, h1 + 28, -134), DROITE), seuil=60)


def berceau():
    """cadre plat boulonné sur l'arrière de la platine : il porte le pied de l'alternateur"""
    return ex(ch([(-84, 128), (-84, -101), (84, -101), (84, 128), (50, 128), (50, -66), (-50, -66), (-50, 128)]), 130.4, 136, "gb_noir", M=FH)


def plots():
    """caoutchoucs : quatre cales sous les pieds du moteur, deux silentblocs sous le pied de l'alternateur"""
    p = somme([bo(s * 120 - 21, s * 120 + 9, 130.1, 135.9, a - 18, a + 18, "caoutchouc_noir") for s in (-1, 1) for a in G.PIEDS["a"]])
    return p + somme([rv([(136, 13.5), (139, 12), (154, 12), (157, 13.5)], 10, "caoutchouc_noir", rp((s * 66, 0, -84.5), HAUT)) for s in (-1, 1)])


# ================================================================== 10. platine
TUBE = (150.0, 280.0)                                                             # descente de l'échappement (x, a) : entre les deux dernières traverses du châssis, dans une échancrure de la platine
FIX_PLATINE = [(s * 152, a) for s in (-1, 1) for a in (105, 220, 340)]            # boulons au droit des trois traverses du module châssis


def platine():
    """platine d'acier sous le moteur, posée sur les trois traverses ; échancrure pour l'échappement, jour d'allègement devant"""
    (a0, a1), x, (h0, h1) = G.PLATINE["a"], G.PLATINE["x"], G.PLATINE["h"]; tx, ta = TUBE; r = 18.0
    C_ = [(-x, a0 + 14), (-x + 14, a0), (x - 14, a0), (x, a0 + 14), (x, ta - r)] + [(tx - r * math.sin(t), ta - r * math.cos(t)) for t in np.linspace(0, PI, 7)] + [(x, ta + r), (x, a1 - 14), (x - 14, a1), (-x + 14, a1), (-x, a1 - 14)]
    return bl(ch(C_), h0 + .3, h1, .8, "gb_noir", .8, trous=[ch(rect(150, 40, 9, 0, 386, 45))], M=FH)


def visserie_platine():
    return pose(v_bride(8), [((x, 130, q), HAUT) for x, q in FIX_PLATINE]) + pose(v_hex(8), [((s * 66, 136, q), HAUT) for s in (-1, 1) for q in (88, 118)]) + pose(v_hex(8), [((s * 66, 162, -84.5), HAUT) for s in (-1, 1)])


# ================================================================== 11. échappement
_s = np.array(SORTIE); _o = BOUT_POT + (0, G.MOTEUR["h_pieds"], G.MOTEUR["a"]); X_T = 184.3; R_ECH = 13.5
ECH = [tuple(_o + _s * 14), (X_T, _o[1] + _s[1] * (X_T - _o[0]) / _s[0], 187), (X_T, 262, 187), (TUBE[0], 178, TUBE[1]), (TUBE[0], 106, TUBE[1])]


def echappement():
    """tube d'inox court : de la sortie du pot vers le bas, derrière puis sous le solénoïde, enfin à travers l'échancrure de la platine ; embout biseauté ; collier du haut et bride sur le carter"""
    Q = coude(np.array(ECH) * m, [q * m for q in (26, 44, 40)], 25); p = balaye(Q, R_ECH * m, 12, "inox_bleui", bouts=False); (x, a), n, R = TUBE, 14, []
    for r, h, b in ((15.8, 116, 0), (15.8, 94, 1), (14.2, 94, 1), (14.2, 112, 0)): R.append([(x + r * math.cos(2 * PI * i / n), h + b * .55 * r * math.cos(2 * PI * i / n), a + r * math.sin(2 * PI * i / n)) for i in range(n)])
    p = p + peau(R, "inox_poli", bouts=(False, False)) + rv([(116, 15.8), (118, 14.8), (118, 13)], n, "inox_poli", rp((x, 0, a), HAUT)) + rv([(111, 0), (111, 14.4)], n, "noir_mat", rp((x, 0, a), HAUT))      # fond de suie : arrête le regard dans le tube
    M = rp(_o + _s * 18, SORTIE, (0, 0, 1)); p = p + rv([(-5.5, 16), (-5.5, 17.8), (5.5, 17.8), (5.5, 16)], 14, "gb_zingue", M) + bo(16, 27, -5, 5, -5.5, 5.5, "gb_zingue", 0, M) + v_hex(5).T(M @ tra(22 * m, 5 * m, 0) @ rot("X", -90))
    i = int(np.argmax(Q[1:, 1] < 268 * m)); t = Q[i + 1] - Q[i]; c = (Q[i] + t * (268 * m - Q[i, 1]) / t[1]) / m; y, z = c[1], c[2]                                # bride basse : elle suit la pente du tube, une patte vissée sur le carter la tient
    return p + rv([(-5, 13.4), (-5, 15.2), (5, 15.2), (5, 13.4)], 12, "gb_zingue", rp(c, t, (-1, 0, 0))) + bo(129, c[0] - 13, y - 4, y + 4, z - 2.5, z + 2.5, "gb_zingue") + bo(126.6, 129.4, y - 10, y + 6, z - 17, z + 4, "gb_zingue") + v_hex(6).T(rp((129.4, y - 2, z - 9.5), GAUCHE))


def ecran():
    """écran thermique d'inox en demi-coque : il protège le solénoïde du démarreur et son câble, posé sur le tube par deux brides"""
    a, b = np.array(ECH[2], float), np.array(ECH[3], float); t = (b - a) / np.linalg.norm(b - a); M = rp(a, t, HAUT); L = np.linalg.norm(b - a); A = np.radians(np.linspace(-78, 78, 8)); C_ = [(21.5 * math.cos(q), 21.5 * math.sin(q)) for q in A] + [(20.3 * math.cos(q), 20.3 * math.sin(q)) for q in A[::-1]]
    return ex(C_, 26, L - 22, "isolant_alu", M=M) + somme([rv([(z, 13.5), (z, 20.5), (z + 9, 20.5), (z + 9, 13.5)], 8, "gb_zingue", M, ang0=-80, tour=160) for z in (36, L - 42)])


# ================================================================== 12. organes électriques
PLAN_EQ = 349.0                                                                   # dessus de l'équerre d'équipement


def equerre():
    """équerre zinguée vissée sur la boîte grise : elle porte le contacteur de batterie et la barre de masse, et derrière elle le redresseur (plan : tôle à h 350 et organe pendu entre a -207 et -165)"""
    C_ = [(-104, 346), (-104, 349), (-205.4, 349), (-207, 347.4), (-207, 288), (-204, 288), (-204, 346)]; return ex(cd(C_), -96, 62, "gb_zingue", M=FD) + pose(v_creuse(5, n=6), [((x, 349, a), HAUT) for x in (-54, 88) for a in (-112, -158)])


RED = dict(x=(-20.0, 74.0), h=(298.0, 332.0), a=(-237.0, -207.3)); X_RED = [-10 + 18.5 * i for i in range(5)]      # pont redresseur ; bornes : trois alternatives, plus, moins


def redresseur():
    """pont redresseur noir et ses cinq bornes, serré sur un radiateur à ailettes"""
    p = bo(*RED["x"], *RED["h"], *RED["a"], PLAST, 1.6) + pose(v_hex(5.4, CUIV, 1.0), [((x, 315, RED["a"][0]), ARRIERE) for x in X_RED]); n = 8; C_ = [(-203.8, 289)]
    for i in range(n): h = 290 + 7.2 * i; C_ += [(-198.5, h), (-170, h + .3), (-170, h + 1.9), (-198.5, h + 2.2)]
    return p + ex(cd(C_ + [(-198.5, 345), (-203.8, 345)]), -92, 58, "anodise_noir", M=FD)


CONT = (12.0, -136.0); BAR = (72.0, -182.0)                                       # contacteur (x, a) ; milieu de la barre de masse


def contacteur():
    """contacteur de batterie : bobine zinguée, tête isolante, deux gros goujons de cuivre et deux bornes de commande"""
    x, a = CONT; M = rp((x, PLAN_EQ, a), HAUT, (1, 0, 0)); p = rv([(0, 23), (2.4, 23), (2.4, 18.6), (37, 18.6)], 14, "gb_zingue", M, seuil=40) + rv([(36, 18.6), (36, 21), (48, 21), (50, 18.5), (50, 0)], 14, PLAST, M, seuil=50) + bo(-2, 2, -16, 16, 49.5, 58, PLAST, 0, M)
    p = p + somme([cable([(x + s * 7, 377, a + 23), (x + s * 6.6, 377, a + 32), (x + s * 5, 371, a + 40), (x + s * 4, 368, a + 46)], 1.9, "gb_rouge" if s > 0 else "gb_gaine", 5, 40) for s in (-1, 1)])      # commande de la bobine, depuis la boîte à bornes
    return p + somme([rv([(49, 4), (69, 4), (69, 0)], 7, CUIV, M @ tra(s * 11.5 * m, 0, 0)) for s in (-1, 1)]) + somme([bo(s * 7 - 2.5, s * 7 + 2.5, -25, -18, 24, 30, CUIV, 0, M) for s in (-1, 1)])


def barre_masse():
    """barre de masse en cuivre sur deux isolateurs"""
    x, a = BAR; return bo(x - 27, x + 23, 364, 368, a - 8, a + 8, CUIV) + somme([rv([(349, 6.4), (364, 6.4)], 7, "gb_rouge", rp((x + s, 0, a), HAUT)) for s in (-14, 14)]) + pose(v_hex(5), [((x + s, 368, a), HAUT) for s in (-14, 14)])


REG = dict(x=(-99.0, -53.0), h=(368.0, 403.0), a=(-96.0, -26.0))


def regulateur():
    """régulateur de tension RS525 dans son boîtier, posé sur l'alternateur par deux équerres ; son câble va à la boîte à bornes"""
    (x0, x1), (h0, h1), (a0, a1) = REG["x"], REG["h"], REG["a"]; p = bo(x0 + 1.4, x1, h0, h1, a0, a1, "gb_sombre", 1.4) + bo(x0 - .6, x0 + 1.6, h0 - .8, h1 + .8, a0 - .8, a1 + .8, "gb_sombre", .8)
    p = p + pose(v_hex(3.4, h=.6), [((x0 - .5, h, a), DROITE) for h in (h0 + 3.6, h1 - 3.6) for a in (a0 + 3.6, a1 - 3.6)]) + somme([bo(-92, -56, 360, 368.4, a - 7, a + 7, "gb_zingue") for a in (-84, -38)]) + etoupe((-74, 386, a1), AVANT, 3.6, 7)
    return p + cable([(-74, 386, -8), (-73.5, 385.5, 2), (-66, 383, 10.5), (-54, 379, 10.5), (-46.5, 375.5, 1), (-44.5, 372.6, -12), (-41, 371.6, -22), (-33, 371.4, -27.5)], 3.4, "gb_gaine", 7, 19) + rv([(-.4, 5.2), (3, 5.2), (4, 3)], 6, "caoutchouc_noir", rp((-34, 371.4, -26.8), DROITE), seuil=70)


# ================================================================== 13. faisceaux
R_C = 5.5                                                                         # gros câbles de 11 mm : ils passent dans les presse-étoupes de la batterie (alésage 11,2 mm au module châssis)


def _cosse(M, r, q, t, l=8.0):
    """cosse étamée : palette, écrou, douille sertie de q vers t ; rend la pièce et le départ du câble"""
    return ex([(-6, -7), (0, -8), (l + r, -r - .6), (l + r, r + .6), (0, 8), (-6, 7)], 0, 2.4, "visserie", M=M) + v_hex(6.6).T(M @ tra(0, 0, 2.4 * m)) + rv([(0, 0), (1.6, r + 1.4), (15, r + 1.4), (15.4, r - .3)], 7, "visserie", rp(q, t)), q + np.array(t, float) * 13


def cosse(o, n, d, r=R_C):
    """cosse droite ; o : pied sur la borne (mm), n : axe du goujon, d : direction du câble"""
    o, n, d = np.array(o, float), np.array(n, float), np.array(d, float); return _cosse(rp(o, n, d), r, o + d * 11 + n * r * .7, d)


def oeillet(o, d, r):
    """petite cosse à œil prise sous l'écrou d'un goujon vertical : anneau plat et douille sertie, tournés vers d"""
    o, d = np.array(o, float), np.array(d, float) / np.linalg.norm(d); return rv([(-1.2, 0), (-1.2, 7.4), (1.2, 7.4), (1.2, 0)], 8, "visserie", rp(o, HAUT)) + rv([(6.0, 0), (6.0, r + .3), (7.4, r + 1.1), (18.5, r + 1.1), (18.8, r - .3)], 7, "visserie", rp(o, d), seuil=30)


def cosse_coudee(b, d, r=R_C):
    """cosse coudée à 90 degrés sur un goujon tourné vers l'arrière : la douille part vers l'arrière, décalée de d"""
    b, d = np.array(b, float), np.array(d, float); return _cosse(rp(b, ARRIERE, d), r, b + d * (r + 8), ARRIERE)


def cable(P, r, fin, n=7, ang=16.0): return balaye(allege(souple(np.asarray(P, float) * m, .08), ang, 5.0), r * m, n, fin, bouts=False)


def gaine(P, r, creux, pas_, n=8):
    """gaine annelée : anneaux de pas_ mm, rayon r au sommet"""
    Q = souple(np.array(P, float) * m, .02); L = float(B.longueur(Q)[-1]); k = 2 * max(2, round(L / m / pas_)); S = np.array([B.au_long(Q, L * i / k)[0] for i in range(k)] + [Q[-1]]); return balaye(S, np.where(np.arange(k + 1) % 2 == 0, r - creux, r) * m, n, "tuyau_annele", bouts=False)


def _en(P, a):
    """point et direction du câble P (tel que cable() le dessine) au premier passage à l'abscisse a"""
    Q = allege(souple(np.array(P, float) * m, .08), 16.0, 5.0); i = int(np.argmax((Q[:-1, 2] - a * m) * (Q[1:, 2] - a * m) <= 0)); t = Q[i + 1] - Q[i]; return (Q[i] + t * (a * m - Q[i, 2]) / t[2]) / m, t / np.linalg.norm(t)


def bride(P, Q, a, x):
    """bride de plastique qui serre deux câbles l'un sur l'autre et se visse sur l'alternateur en x"""
    (p, t), (q, _) = _en(P, a), _en(Q, a); c = (p + q) / 2; e = math.dist(p, q) / 2; M = rp(c, t, p - c)
    return ex(enveloppe([(e, 0, R_C + 2.6), (-e, 0, R_C + 2.6)], 6), -3, 3, PLAST, M=M) + bo(x, c[0], c[1] - 5, c[1] + 5, c[2] - 3, c[2] + 3, PLAST)


BAT = lambda x: [(x, 392, -366.4), (x, 391.6, -348)]                              # sortie des presse-étoupes de la batterie


def faisceaux():
    """rend {nom: (groupe, Piece)} ; chaque câble a deux bouts raccordés"""
    F = {}; h_c = PLAN_EQ + 60.0; cx, ca = CONT; bx, ba = BAR; a0 = RED["a"][0] - 5; bt = "gb_gaine"
    p, s = cosse((cx - 11.5, h_c, ca), HAUT, ARRIERE); F["CABLE_PLUS"] = "CHARIOT", p + cable(BAT(-60) + [(-57, 387, -310), (-46, 385, -262), (-18, 397, -204), tuple(s)], R_C, "gb_rouge")
    p, s = cosse((bx - 21, 368, ba), HAUT, ARRIERE); F["CABLE_MOINS"] = "CHARIOT", p + cable(BAT(60) + [(59, 382, -310), (54, 371, -262), tuple(s)], R_C, bt)
    # contacteur -> solénoïde et barre de masse -> bloc moteur, côte à côte sur le flanc gauche de l'alternateur
    p, s = cosse((cx + 11.5, h_c, ca), HAUT, GAUCHE); p2, s2 = cosse_coudee((SOL[0], G.MOTEUR["h_pieds"] + BORNE_B, G.MOTEUR["a"] - 13.3), DROITE); r = [tuple(s), (66, 411, -134), (88, 402, -122), (102, 383, -97), (108, 360, -68), (109.5, 341, -40), (109.5, 323, 8), (111, 306, 56), (121, 291, 108), (136, 284, 146), tuple(s2)]
    k, s = cosse((bx + 16, 368, ba), HAUT, GAUCHE); k2, s2 = cosse_coudee((113.0, G.MOTEUR["h_pieds"] + 134, G.MOTEUR["a"] - 93 - 5.0), BAS); q = [tuple(s), (128, 368, -177), (138, 357, -158), (133, 343, -126), (119, 332, -84), (109.5, 328.4, -42), (109.5, 309.6, 8), (111, 291, 50), (113, 268, 74), tuple(s2)]
    F["CABLE_DEMARREUR"] = "MOTEUR", p + p2 + cable(r, R_C, "gb_rouge") + bride(r, q, -40, 96) + bride(r, q, 25, 97); F["CABLE_MASSE"] = "MOTEUR", k + k2 + cable(q, R_C, bt)
    # gaines annelées vers les presse-étoupes du caisson du pupitre
    F["GAINE_ALTERNATIF"] = "CHARIOT", gaine([(-112, 373, -134), (-122, 374.5, -133), (-139, 385, -130), (-148.5, 402, -124), (-150, 413, -120), (-150, 424, -120)], 10.4, 1.8, 6.8)
    F["GAINE_COMMANDE"] = "CHARIOT", etoupe((6, 380.5, -56), HAUT, 10.4, 10) + gaine([(6, 393, -56), (6, 400, -56), (4, 407, -57.4), (.6, 415, -59.6), (0, 424, -60)], 10.4, 1.8, 6.8)
    # redresseur : arrivée alternative depuis la boîte grise, départs vers le contacteur et la masse
    F["CABLES_REDRESSEUR"] = "MOTEUR", etoupe((-62, 300, BOITE["a"][0] - 2.4), ARRIERE, 5.4) + cable([(-62, 300, -182), (-62, 300, -206), (-55, 302, -234), (-40, 307, -250), (-26, 311, -254)], 5.4, "cable_blanc") \
        + somme([cable([(-28, 311, -254), (x - 9, 314, -254), (x, 315, a0)], 2.3, bt, 5, 30) for x in X_RED[:3]]) + cable([(X_RED[3], 315, a0), (44, 318, -254), (32, 340, -254), (10, 364, -232), (-14, 377, -208), (-24, 390, -184), (-20, 400, -158), (-15, 402.6, -144.6)], 4.4, "gb_rouge", 7, 24) + oeillet((cx - 11.5, 402.4, ca), (-.86, 0, -.51), 4.4) \
        + cable([(X_RED[4], 315, a0), (66, 318, -254), (76, 338, -254), (76, 361, -224), (72, 369.5, ba - 12), (72, 370, ba)], 4.4, bt, 7, 24) + v_hex(5).T(rp((72, 368, ba), HAUT))
    # sécurité de température (thermocontact de la culasse) et arrêt du moteur (électro-aimant) : de la boîte à bornes, ils suivent le couvercle arrière du moteur
    t = (-42.0, 136 + 356, 212 - 52.6); F["CABLE_THERMOSTAT"] = "MOTEUR", rv([(-1, 7), (4, 7), (4, 4.6), (9, 4.6)], 6, CUIV, rp(t, ARRIERE), seuil=20) + rv([(8, 5.4), (17, 5.0), (20, 3)], 7, PLAST, rp(t, ARRIERE)) + cable([_dp(t, ARRIERE, 18), _dp(t, ARRIERE, 25), (-43, 476, 130), (-43, 430, 129), (-37, 394, 118), (-22, 380, 90), (-6, 374.5, 50), (0, 373.5, 24), (2, 369, -4), (2, 368, -22)], 3.2, bt) + rv([(0, 6.4), (3.4, 5.2), (3.4, 3)], 8, "caoutchouc_noir", rp((2, 368, -20), AVANT))
    s = (STOP[0], STOP[1] + 136, 212 - 58.0); F["CABLE_ARRET"] = "MOTEUR", etoupe((-20, 368, -20), AVANT, 3.4, 7) + cable([(-20, 368, -3), (-21, 370, 8), (-26, 374, 26), (-45, 372, 60), (-76, 361, 94), (-106, 340, 109), (-128, 304, 109), (-139, 270, 111), (-149, 246, 123), (-161, 231, 139), s], 3.4, bt)
    return F


def _dp(p, d, l): return tuple(np.array(p, float) + np.array(d, float) * l)


DENSITE = dict(CARTER=.85, CYLINDRE=.5, PLATINE=.7, BERCEAU=.5, PLOTS=.6, VENTILO=.6, CLOCHE=.8, VOLUTE=.9, ALTERNATEUR=.9, BOITIER_AR=.9, REDRESSEUR=.75, EQUERRE=.8, RESERVOIR=1.15, POT=1.1, LANCEUR=1.3, CULBUTEURS=1.4, COMMANDES=1.4, BOUCHON_RESERVOIR=1.5, BOUCHON_HUILE=1.5,
    BOUCHONS_CARTER=1.4, POIGNEE_LANCEUR=1.4, FILTRE_GAZOLE=1.3, INJECTION=1.3, ANNEAU=1.4, CONTACTEUR=1.3, BARRE_MASSE=1.3, DEMARREUR=1.15, VIS=1.3, COLLIERS=1.3)      # texture : plus de pixels aux petites pièces regardées de près, moins aux grandes surfaces unies ou cachées


def pieces():
    L = []

    def a(p, nom, libelle, ref, ecl, os_="MOTEUR", E=ME, angle=50.0, **k):
        if isinstance(p, Piece): s = getattr(p, "sens", False); p = p.T(E) if E is not None else p; p.sens = s or k.get("ouvert", 0) == 1; p.angle = angle
        L.append(dict(p=p, nom=nom, os_=os_, libelle=libelle, ref=ref, eclate=ecl, atlas="N", **k))
    O = dict(ouvert=1)                                                            # faces cachées contre la pièce voisine laissées ouvertes : économie de triangles
    a(carter(), "MOT_CARTER", "Carter moteur en aluminium moulé : porte le vilebrequin et l'huile, posé par ses quatre pieds", "[M] [P] [E]", (0, 0, 0), **O)
    a(bouchons_carter(), "MOT_BOUCHONS_CARTER", "Bouchons de vidange d'huile et jauge de niveau", "[M] [E]", (0, -3, 0), **O)
    a(volute(), "MOT_VOLUTE", "Volute du ventilateur : guide l'air frais du volant vers les ailettes du cylindre", "[M] [P]", (0, 0, 8), **O)
    a(ventilateur(), "MOT_VENTILO", "Volant moteur à aubes : ventilateur de refroidissement entraîné par le vilebrequin", "[M] [E]", (0, 0, 12), os_="VENTILO", **O)
    a(lanceur(), "MOT_LANCEUR", "Lanceur à rappel : capot percé de fentes par où entre l'air de refroidissement", "[M] [P]", (0, 0, 18), **O)
    a(poignee(), "MOT_POIGNEE_LANCEUR", "Poignée en T et corde du lanceur : démarrage à la main de secours", "[M] [P]", (-6, 0, 22), **O)
    a(reservoir(), "MOT_RESERVOIR", "Réservoir de gazole de 4,3 litres en polyéthylène noir", "[M] [P]", (0, 12, 6), E=None)
    a(pattes_reservoir(), "MOT_PATTES_RESERVOIR", "Pattes du réservoir et leurs rondelles de caoutchouc", "[M] [P]", (0, 11, 4), **O)
    a(bouchon(), "MOT_BOUCHON_RESERVOIR", "Bouchon cranté du réservoir de gazole", "[M] [P]", (0, 18, 6), **O)
    a(filtre_air(), "MOT_FILTRE_AIR", "Filtre à air : embase d'aluminium et couvercle à molette", "[M] [P]", (-14, 4, 0), **O)
    a(pot(), "MOT_POT", "Protège-pot nervuré, collecteur et sortie d'échappement du moteur", "[M] [P] [E]", (14, 4, 0), **O)
    a(culbuteurs(), "MOT_CULBUTEURS", "Couvre-culbuteurs et plaque du reniflard", "[M] [P]", (0, 10, 0), **O)
    a(bouchon_huile(), "MOT_BOUCHON_HUILE", "Bouchon orange de remplissage d'huile", "[P]", (0, 13, 0), **O)
    a(cylindre(), "MOT_CYLINDRE", "Cylindre à ailettes, culasse et tôle de guidage d'air", "[M] [E]", (0, 5, 0))
    a(injection(), "MOT_INJECTION", "Pompe d'injection, tuyau d'acier haute pression et porte-injecteur", "[P] [E]", (-3, 9, 2), **O)
    a(filtre_gazole(), "MOT_FILTRE_GAZOLE", "Filtre à gazole entre le réservoir et la pompe", "[M] [P]", (-9, 0, 6), **O)
    a(durites(), "MOT_DURITES", "Durites de gazole : réservoir vers filtre, filtre vers pompe, retour de l'injecteur vers le réservoir", "[P] [E]", (-6, 2, 8), **O)
    a(colliers(), "MOT_COLLIERS", "Colliers à vis des durites de gazole", "[P]", (-6, 3, 8), niv=2, **O)
    a(commandes(), "MOT_COMMANDES", "Plaque des commandes : levier de régime et électro-aimant d'arrêt du moteur", "[M] [E]", (-10, 0, 0), **O)
    a(demarreur(), "MOT_DEMARREUR", "Démarreur électrique 24 V et son solénoïde", "[M] [E]", (10, 0, -4), **O)
    a(anneau(), "MOT_ANNEAU", "Anneau de levage du moteur", "[M] [P]", (0, 14, 0), **O)
    a(visserie(), "MOT_VIS", "Visserie du moteur", "[M] [P] [E]", (0, 0, 24), niv=1, **O)
    H = dict(E=None)
    a(cloche(), "MOT_CLOCHE", "Cloche d'accouplement ajourée entre le moteur et l'alternateur", "[M] plan [E]", (0, 0, -4), **H, **O)
    a(alternateur(), "MOT_ALTERNATEUR", "Alternateur 400 Hz AB100 : profilé d'aluminium à ailettes, plaque, boîte à bornes et pied", "[P] [M] plan [E]", (0, 0, -9), angle=35.0, **H, **O)
    a(boitier(), "MOT_BOITIER_AR", "Boîte grise des raccordements de l'alternateur, avec sa fente à barrette", "[P] [M] plan", (0, 0, -14), **H, **O)
    a(berceau(), "MOT_BERCEAU", "Berceau arrière : porte le pied de l'alternateur", "[E]", (0, -4, -6), os_="CHARIOT", **H)
    a(platine(), "MOT_PLATINE", "Platine d'acier qui porte le moteur sur les traverses du châssis", "[M]", (0, -5, 0), os_="CHARIOT", **H)
    a(plots(), "MOT_PLOTS", "Cales et silentblocs de caoutchouc : isolent le châssis des vibrations", "[M] [E]", (0, -3, 0), os_="CHARIOT", **H, **O)
    a(visserie_platine(), "MOT_VIS_PLATINE", "Boulons de la platine sur les traverses, du berceau et du pied de l'alternateur", "[E]", (0, -2, 0), os_="CHARIOT", niv=1, **H, **O)
    a(echappement(), "MOT_ECHAPPEMENT", "Tube d'échappement en inox : conduit les gaz du pot sous la platine ; collier et bride", "[E]", (12, -4, 0), **H, **O)
    a(ecran(), "MOT_ECRAN", "Écran thermique : protège le démarreur et son câble de la chaleur du tube", "[E]", (15, 0, 0), **H, **O)
    a(equerre(), "MOT_EQUERRE", "Équerre d'équipement vissée sur la boîte grise", "[M] plan [E]", (0, 5, -15), **H, **O)
    a(redresseur(), "MOT_REDRESSEUR", "Pont redresseur sur son radiateur : change le courant alternatif en 28 V continu", "[E]", (0, 0, -20), **H, **O)
    a(contacteur(), "MOT_CONTACTEUR", "Contacteur de batterie : coupe le circuit du démarreur", "[E]", (0, 9, -15), **H, **O)
    a(barre_masse(), "MOT_BARRE_MASSE", "Barre de masse : réunit la batterie, le redresseur et le bloc moteur", "[E]", (5, 9, -15), **H, **O)
    a(regulateur(), "MOT_REGULATEUR", "Régulateur de tension RS525 et son câble vers la boîte à bornes de l'alternateur", "[R] modèle [E] place", (-6, 6, -9), **H, **O)
    LIB = {"CABLE_PLUS": "Câble rouge : de la batterie au contacteur", "CABLE_DEMARREUR": "Câble rouge : du contacteur au solénoïde du démarreur ; deux brides sur l'alternateur", "CABLE_MOINS": "Câble noir : de la batterie à la barre de masse", "CABLE_MASSE": "Câble noir : de la barre de masse au bloc moteur",
        "GAINE_ALTERNATIF": "Gaine du courant 115/200 V 400 Hz, de l'alternateur au pupitre", "GAINE_COMMANDE": "Gaine du 28 V et de la commande, de l'alternateur au pupitre", "CABLES_REDRESSEUR": "Câbles du redresseur : arrivée alternative, départ 28 V vers le contacteur, retour de masse", "CABLE_THERMOSTAT": "Câble du thermocontact de culasse : arrête le moteur s'il chauffe trop", "CABLE_ARRET": "Câble de l'électro-aimant d'arrêt du moteur"}
    for k, (g, p) in faisceaux().items(): a(p, "MOT_" + k, LIB[k], "[E]", (0, 7, -12) if "GAINE" not in k else (-3, 5, -10), os_=g, angle=55.0, **H, **O)
    f = _champ_reservoir(); q = [(85, 315.5), (107, 315.5), (129, 315.5), (129, 337.5), (129, 359.5), (107, 359.5), (85, 359.5), (85, 337.5), (85, 315.5)]; P = _lance(f, [(x, y, 112) for x, y in q], [(0, 0, 1)] * len(q))      # carré gravé sur la face avant du réservoir
    c = np.array([(-17, 435.4, 44), (-20, 435.4, 34), (-19.5, 435.4, 24), (-15.5, 435.4, 14.5), (-8, 435.4, 8.6), (0, 435.4, 6.6), (6, 435.4, 7.4)], float)      # bord du creux autour du bouchon d'huile (photo du dessus)
    LIGNES[:] = [dict(genre="joint", largeur=e, P=[tuple(float(v) for v in (ME @ np.r_[p * m, 1])[:3]) for p in Q]) for e, Q in ((.05, P), (.06, c))]
    for d in L: d["densite"] = DENSITE.get(d["nom"][4:], 1.0)
    return L
