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


def cd(C_): return [(z, y) for z, y in C_]                                        # contour (z, y) pour FD
def cg(C_): return [(-z, y) for z, y in C_][::-1]                                 # contour (z, y) pour FG
def ch(C_): return [(x, -z) for x, z in C_][::-1]                                 # contour (x, z) pour FH


# ================================================================== visserie
def v_bride(d, fin=VIS, tige=0.0, n=8):
    """vis à tête six pans et embase (d = filetage) ; tige : bout de goujon qui dépasse. Dessous ouvert, posé sur la pièce."""
    R = .92 * d; p = rv([(0, 1.18 * d), (.16 * d, 1.08 * d), (.26 * d, .86 * d)], n + 2, fin, seuil=60) + rv([(.14 * d, R), (.72 * d, R), (.84 * d, .80 * R), (.84 * d, .45 * d if tige else 0)], 6, fin, seuil=20)
    return p + (rv([(.8 * d, .46 * d), (.84 * d + tige, .46 * d), (.84 * d + tige + .1 * d, .34 * d), (.84 * d + tige + .1 * d, 0)], 7, fin, seuil=20) if tige else Piece())


def v_creuse(d, fin=VIS, n=10, h=.62):
    """vis à tête cylindrique et empreinte creuse (Torx ou six pans creux)"""
    return rv([(0, .92 * d), (h * d - .14 * d, .92 * d), (h * d, .74 * d), (h * d, .44 * d), (.24 * d, .38 * d), (.24 * d, 0)], n, fin, seuil=20)


def v_petite(d, fin=VIS): return rv([(0, .95 * d), (.6 * d, .95 * d), (.7 * d, .75 * d), (.7 * d, 0)], 6, fin, seuil=20)


def pose(p, L):
    """L : [(point mm, direction)]"""
    return somme([p.T(rp(a, b)) for a, b in L])


AVANT, ARRIERE, HAUT, BAS, GAUCHE, DROITE = (0, 0, 1), (0, 0, -1), (0, 1, 0), (0, -1, 0), (1, 0, 0), (-1, 0, 0)


# ================================================================== 1. carter
def carter():
    """carter d'aluminium moulé : silhouette de la vue arrière du plan coté, pieds, couvercle de distribution, nervures"""
    S = [(-107, 14), (-108, 45), (-120, 62), (-139, 78), (-143, 100), (-143, 204), (-137, 216), (-114, 239), (-60, 241), (-18, 238), (10, 234), (36, 222), (62, 212), (73, 190), (92, 166), (112, 151), (127, 142), (127, 76), (119, 58), (108, 44), (106, 14)]
    p = an(adouci(S, [2, 6, 10, 10, 10, 10, 8, 12, 0, 0, 10, 6, 12, 14, 14, 10, 8, 10, 10, 8, 2], 46), [(2.2, -58), (0, -55.8), (0, 71.8), (2.2, 74)], ALU)
    # couvercle de distribution, un peu en retrait, joint entre les deux
    R = [(-104, 6), (-107, 46), (-122, 62), (-134, 76), (-139, 100), (-139, 200), (-134, 214), (-113, 234), (-60, 237), (-20, 233), (8, 229), (34, 219), (60, 206), (71, 184), (92, 160), (122, 140), (124, 78), (112, 60), (103, 44), (102, 6)]
    p = p + an(adouci(R, [3, 6, 8, 8, 8, 8, 8, 10, 0, 0, 10, 8, 10, 14, 14, 8, 8, 8, 8, 3], 46), [(4, -93), (0, -89), (0, -61), (1.6, -60), (1.6, -57)], ALU, bouts=(True, True))
    # semelle : deux pieds usinés, un bossage par trou
    p = p + bl(rect(260, 141, 7, 0, -3.5), 0, 20, 2.2, ALU, M=FH)
    for s in (-1, 1):
        for z in (-43, 47): p = p + rv([(18, 15.5), (25, 14), (25, 0)], 12, ALU, rp((s * 120, 0, z), HAUT), seuil=60)
    # côté gauche : nervures verticales du bas, platine à fente, petites nervures du haut (photo de trois quarts)
    N = [(106, 19), (128, 19), (128, 26), (117, 60), (126, 80), (106, 80)]
    for z in (-34, 22, 58): p = p + ex(N, z - 4, z + 4, ALU)
    p = p + bl(cg(rect(64, 30, 4, 36, 112)), 124, 133, 1.6, ALU, M=FG) + bl(cg(rect(44, 7, 3.4, 36, 113)), 132, 133.5, .4, "noir_mat", M=FG)
    for i in range(6): p = p + bo(118, 129.5, 128, 147, 8 + 11 * i, 11.5 + 11 * i, ALU, 0)
    # côté droit : bossage de la pompe d'alimentation, appuis de la plaque des commandes
    p = p + bl(cd(adouci([(-16, 148), (33, 148), (33, 180), (24, 184), (20, 194), (6, 194), (2, 184), (-16, 180)], 4, 45)), 138, 150, 1.8, ALU, M=FD) + bl(cd(rect(38, 19, 5, 9, 164)), 149, 151.5, .8, NOIR, M=FD)
    N = [(-106, 19), (-106, 72), (-137, 80), (-119, 58), (-129, 26), (-129, 19)]
    for z in (-34, 22, 58): p = p + ex(N, z - 4, z + 4, ALU)
    return p


def bouchons_carter():
    """bouchons de vidange (un par côté), jauge et bouchon de remplissage bas"""
    p = Piece(); v = rv([(-1, 0), (-1, 9.8), (6.4, 9.8), (7.4, 8.6), (7.4, 0)], 6, "gb_zingue", seuil=20)
    for s in (-1, 1): p = p + v.T(rp((s * 129.6, 14.8, -1.3), (s, 0, 0)))
    M = rp((-138, 119, -76.7), DROITE); p = p + rv([(0, 0), (0, 13.6), (3, 13.6), (3.6, 11.4), (13, 11), (14.4, 9.2), (14.4, 0)], 14, "gb_jaune", M) + bo(-3, 3, -10.5, 10.5, 13.5, 20, "gb_jaune", 1.2, M)
    return p


# ================================================================== 2. volute et lanceur
VOL = [(110, 232), (121, 215), (127, 190), (128.6, 160), (128.4, 134), (126, 112), (118, 83), (102, 50), (80, 30), (56, 16), (28, 7), (0, 3.5), (-26, 6), (-52, 14), (-80, 27.5), (-106, 46), (-124, 64), (-138, 84), (-149, 110), (-155, 138), (-156, 162), (-153, 186), (-147, 212), (-137, 232), (-124, 244), (-90, 247), (-40, 248), (30, 247), (84, 244)]


def _annulaire(C_, z, r, n, fin, sens=1, a0=0.0, c=(0.0, 0.0)):
    """face plane entre un contour quelconque et un trou rond, sans sommet inutile"""
    t = [(c[0] + r * math.cos(a0 + 2 * PI * i / n), c[1] + r * math.sin(a0 + 2 * PI * i / n)) for i in range(n)]; p = ex(C_, 0, 1, fin, [t]); k = len(C_) + n; g = [i for i, f in enumerate(p.f) if all(q < k for q in f)]; q = Piece(); q.v = p.v.copy(); q.v[:, 2] = z * m
    q.f = [p.f[i] for i in g]; q.uv = [p.uv[i] for i in g]; q.m = [fin] * len(g); return B.propre(q), t


def volute():
    """coquille de tôle emboutie du ventilateur : escargot qui s'élargit dans le sens de rotation, lobe du démarreur en haut à gauche, brides de fixation. Le puits du ventilateur est un creux fermé."""
    c0 = (0.0, AX); C_ = VOL; p = an(C_, [(3, 75.5), (0, 78), (0, 112), (3.2, 120), (9.5, 125.4), (14, 126.6)], NOIR, bouts=(True, False)); D_ = rentre(C_, 14); f, t = _annulaire(D_, 126.6, 108.5, 44, NOIR, c=c0); p = p + f
    # puits du ventilateur : paroi et fond noirs
    k = len(t); V = [(x * m, y * m, z * m) for z in (126.6, 104.0) for x, y in t]; F = [(i, k + i, k + (i + 1) % k, (i + 1) % k) for i in range(k)]; per = 2 * PI * 108.5 * m
    U = [[(700 + per * i / k + 9 * (i // 15), 0), (700 + per * i / k + 9 * (i // 15), .9), (700 + per * (i + 1) / k + 9 * (i // 15), .9), (700 + per * (i + 1) / k + 9 * (i // 15), 0)] for i in range(k)]
    q = Piece().ajoute(V, F + [tuple(range(k, 2 * k))], U + [[(800 + V[i][0], V[i][1]) for i in range(k, 2 * k)]], ["noir_mat"] * (k + 1)); p = p + q
    # lobe du démarreur : paroi haute, face en retrait
    L = [(96, 250), (96, 150), (124, 132), (130, 134), (143, 159), (155, 184), (158.4, 202), (154, 222), (143, 238), (128, 248), (112, 252)]
    p = p + an(L, [(2, 74), (0, 76), (0, 114), (1.4, 116), (4.2, 116), (5.2, 114.6), (5.8, 103)], [NOIR] * 6 + [NOIR])
    p = p + rv([(101, 0), (101, 20), (108, 19), (110.8, 15), (110.8, 0)], 16, NOIR, tra(121 * m, 197 * m, 0))                         # couvre-pignon rond du démarreur
    # brides : bas, oreille gauche
    p = p + bl(adouci([(-107, 1.5), (85.5, 1.5), (85.5, 30), (74, 44), (-96, 44), (-107, 30)], [9, 9, 6, 2, 2, 6], 30), 74.4, 79.4, 1.0, NOIR) + bl(enveloppe([(-155.5, 199.7, 10.5), (-141, 186, 13), (-138, 214, 12)], 12), 74.4, 79.6, 1.0, NOIR)
    return p


TROIS = [90, 67, 113.6, 157.7, 23.3, 0, -23.3, -67, -90, -113.6]                  # centres des dix groupes de cinq fentes, relevés sur la vue de face
DEMI = 9.5


def _cone(r): return 131.0 + (103.6 - r) * 60.0 / 30.6                            # cône de la grille : z en fonction du rayon


def lanceur():
    """capot du lanceur : anneau à double lèvre, cône percé de dix groupes de cinq fentes (vrais trous), disque avant avec sa barre et ses deux bras en relief"""
    g = sorted([a % 360 for a in TROIS]); th = []; genre = []
    for i, a in enumerate(g):
        b = g[(i + 1) % 10] + (360 if i == 9 else 0); th += [a - DEMI, a]; genre += [1, 1]; l = b - a - 2 * DEMI; k = max(1, round(l / 8.6)); th += [a + DEMI + l * j / k for j in range(k)]; genre += [0] * k
    n = len(th); rr = [103.6]
    for r in (101.6, 97.0, 92.4, 87.8, 83.2): rr += [r, r - 3.0]
    rr += [76.0]; nr = len(rr); V = []; sa = 30.6 / math.hypot(30.6, 60.0); F, U, X = [], [], []; I = lambda j, i: (j % n) * nr + i
    for a in th:
        c, s = math.cos(a * PI / 180), math.sin(a * PI / 180); V += [(r * c * m, r * s * m, _cone(r) * m) for r in rr]
    coupures = [j for j in range(n) if genre[j] == 0 and genre[j - 1] == 1][::3]; lot = 0; lots = []
    for j in range(n):
        if j in coupures: lot += 1
        lots.append(lot % max(1, len(coupures)))

    def uv(j, i, l): a = (th[j % n] + (360 if j >= n else 0)) * PI / 180 * sa; h = rr[i] / sa * m; return (h * math.cos(a) + 40 * l, h * math.sin(a) + 900)
    def tri(L_, l): F.append(tuple(I(j, i) for j, i in L_)); U.append([uv(j, i, l) for j, i in L_]); X.append(NOIR)
    for j in range(n):
        l = lots[j]; g0, g1 = genre[j - 1] == 1 or genre[j] == 1, genre[j] == 1 or genre[(j + 1) % n] == 1
        if genre[j] == 1:
            for i in range(0, nr - 1, 2): tri([(j, i), (j + 1, i), (j + 1, i + 1), (j, i + 1)], l)
        elif g0 and g1:
            for i in range(nr - 1): tri([(j, i), (j + 1, i), (j + 1, i + 1), (j, i + 1)], l)
        elif g0 or g1:                                                            # bord de fentes d'un seul côté : éventail
            a, b = (j, j + 1) if g0 else (j + 1, j); h = nr // 2
            for i in range(nr - 1):
                o = (b, 0) if i < h else (b, nr - 1); q = [(a, i), o, (a, i + 1)]; tri(q if g0 else q[::-1], l)
            q = [(a, h), (b, 0), (b, nr - 1)]; tri(q if g0 else q[::-1], l)
        else: tri([(j, 0), (j + 1, 0), (j + 1, nr - 1), (j, nr - 1)], l)
    # tranches des fentes : 2,2 mm de tôle vers l'intérieur
    nx = np.array([60.0, 30.6]) / math.hypot(60.0, 30.6); o = len(V); W = []
    for a in th:
        c, s = math.cos(a * PI / 180), math.sin(a * PI / 180); W += [((r - 2.4 * nx[0]) * c * m, (r - 2.4 * nx[0]) * s * m, (_cone(r) - 2.4 * nx[1]) * m) for r in rr]
    e = 2.4 * m; k = 0
    for j in range(n):
        if genre[j] != 1: continue
        for i in range(1, nr - 1, 2):
            bords = [((j, i), (j + 1, i)), ((j + 1, i + 1), (j, i + 1))] + ([((j, i + 1), (j, i))] if genre[j - 1] == 0 else []) + ([((j + 1, i), (j + 1, i + 1))] if genre[(j + 1) % n] == 0 else [])
            for a, b in bords:
                A, B_ = I(*a), I(*b); w = math.dist(V[A], V[B_]); F.append((B_, A, A + o, B_ + o)); k += 1; U.append([(1200 + w, 3 * (k % 4)), (1200, 3 * (k % 4)), (1200, 3 * (k % 4) + e), (1200 + w, 3 * (k % 4) + e)]); X.append(NOIR)
    p = garde_sens(Piece().ajoute(V + W, F, U, X)); p = B.propre(p)
    # anneau de base à double lèvre, arrondi et disque avant
    p = p + rv([(124.2, 105), (124.2, 112.6), (128.8, 113.6), (129.8, 109), (133.6, 107), (131.2, 102.4)], 40, NOIR, seuil=80) + rv([(_cone(76.6), 76.6), (190.4, 72.4), (194.0, 66.0), (194.0, 0)], 40, NOIR, seuil=70)
    p = p + rv([(128, 60), (186, 60), (186, 0)], 12, "noir_mat")                  # tambour intérieur : arrête le regard dans le cône
    # barre et bras en relief sur le disque (coordonnées tournées de 45 degrés : u le long de la barre, v vers le bas à droite)
    R = 69.6; b = 18.4; fr = lambda v: math.sqrt(R * R - v * v); r2 = math.sqrt(.5); tourne = lambda u, v: (r2 * u + r2 * v, r2 * u - r2 * v)
    E_ = [(-fr(b), -b), (fr(b), -b), (R, 0), (fr(b), b), (19, b), (16, b + 3), (16, fr(16)), (7, fr(7)), (7, b + 4), (3, b), (-12, b), (-16, b + 4), (-16, fr(16)), (-30, fr(30)), (-30, b + 4), (-34, b), (-fr(b), b), (-R, 0)]
    p = p + an([tourne(u, v) for u, v in E_], [(0, 193.6), (0, 196.0), (1.4, 197.8)], NOIR, bouts=(False, True))
    # la barre et les bras continuent sur l'arrondi et le cône, jusqu'aux creux des vis
    for d, e, w in (((1, 0), (0, 1), (-b, b, 91)), ((-1, 0), (0, 1), (-b, b, 91)), ((0, 1), (1, 0), (7, 16, 99)), ((0, 1), (1, 0), (-30, -16, 99))):
        K = []; f = []; W1, W2, fin_ = w
        for r in (66.5, 73.6, 78.0, fin_):
            for q in (W1, W2):
                t = math.sqrt(max(r * r - q * q, 1.0)); u, v = d[0] * t + e[0] * q, d[1] * t + e[1] * q; x, y = tourne(u, v); z = 197.8 if r < 70 else 195.2 if r < 75 else _cone(r) + 1.6; k = 1.0 if r < 75 else 1.012; K += [(x * k * m, y * k * m, z * m), (x * m * .985, y * m * .985, (min(_cone(max(r, 70.0)), 192.0) - 1.5) * m)]
        for i in range(3): a, c = 4 * i, 4 * (i + 1); f += [(a, a + 2, c + 2, c), (a + 1, a, c, c + 1), (a + 2, a + 3, c + 3, c + 2)]
        f.append((12, 14, 15, 13)); K = np.array(K); mil = K.mean(0) - (0, 0, .4); g = []
        for q in f:
            P = K[list(q)]; nn = np.cross(P[1] - P[0], P[2] - P[0]); g.append(q if nn @ (P.mean(0) - mil) > 0 else q[::-1])
        p = p + Piece().ajoute(K, g, [[(1300 + 5 * i + (c in (1, 2)) * math.dist(K[q[0]], K[q[1]]), (c > 1) * math.dist(K[q[1]], K[q[2]])) for c in range(4)] for i, q in enumerate(g)], NOIR)
    # guide de corde : bossage du côté droit
    p = p + bl(adouci([(-118, -4), (-84, 8), (-80, 24), (-96, 30), (-116, 20)], 5, 45), 128, 158, 3.0, NOIR)
    q = p.T(tra(0, AX * m, 0)); q.sens = True; return q


def ventilateur():
    """volant à aubes, vu à travers les fentes ; dans le repère du vilebrequin"""
    p = rv([(106.5, 0), (106.5, 104), (111, 104), (111, 60), (120, 52), (120, 0)], 32, ALU); n = 22
    for i in range(n):
        t = 2 * PI * i / n; L = [np.array([r * math.cos(t + d), r * math.sin(t + d)]) for r, d in ((61, 0.0), (102.5, .16))]; u = (L[1] - L[0]) / np.linalg.norm(L[1] - L[0]) * 1.3; w = np.array([u[1], -u[0]])
        p = p + ex([tuple(L[0] + w), tuple(L[1] + w), tuple(L[1] - w), tuple(L[0] - w)], 110.6, 124.5, ALU)
    return p.T(tra(0, AX * m, 0))


# ================================================================== 3. réservoir
def plan_capot(jeu):
    """faces intérieures du capot fermé, dans le repère du moteur, rentrées de jeu mm : pans et facettes de coin des deux côtés"""
    L = []
    for s in (1, -1):
        for a, b, c in ("ABD", "BID"):
            p = [np.array(G.C_CAPOT[q], float) * (s, 1, 1) - (0, G.MOTEUR["h_pieds"], G.MOTEUR["a"]) for q in (a, b, c)]; n = np.cross(p[1] - p[0], p[2] - p[0]); n /= np.linalg.norm(n); n = n if n @ (p[0] - np.array([0, 300, 0])) > 0 else -n; L.append(((p[0] - n * (G.CAPOT["ep"] + jeu)) * m, n))
    return L


def reservoir():
    """réservoir de polyéthylène noir : bandeau d'étiquette en creux, gorge verticale du joint de soudure, carré en creux, cuvette du bouchon et ses deux rigoles, pattes de fixation. Les coins suivent le capot."""
    M = FD; pr = [(81, 257), (81, 436), (126, 436), (191, 392), (196.5, 380), (196.5, 290), (174, 257)]
    f = C.prisme(_c(pr), M, -188 * m, 182 * m, .24); f = C.inter(f, C.plan(P3((184, 279, 0)), (.9983, .0587, 0)), C.plan(P3((-177, 362, 0)), (-.9984, .056, 0)), r=1.0)
    for p, n in plan_capot(7.0): f = C.inter(f, C.plan(p, n), r=.9)
    b = C.pave(tra(-160 * m, 337.5 * m, 140 * m), 448 * m, 53 * m, 200 * m, .02); f = C.union(C.inter(f, lambda P, b=b: -b(P), r=.05), C.gonfle(f, -3.4 * m), r=.05)                 # bandeau
    g = C.pave(tra(71.5 * m, 340 * m, 140 * m), 14.6 * m, 400 * m, 300 * m, .05); f = C.union(C.inter(f, lambda P, g=g: -g(P), r=.07), C.gonfle(f, -3.2 * m), r=.07)                # gorge
    q = C.pave(tra(107 * m, 337.3 * m, 200 * m), 44 * m, 43.5 * m, 60 * m, .03); f = C.union(C.inter(f, lambda P, q=q: -q(P), r=.02), C.gonfle(f, -1.5 * m), r=.02)
    f = C.moins(f, C.cylindre(P3((0, 420.5, 134)), P3((0, 470, 134)), 44 * m, .12, 52 * m), r=.12)                                                                              # cuvette
    f = C.union(f, C.cylindre(P3((0, 392, 134)), P3((0, 424.5, 134)), 29 * m, .05, 26 * m), r=.16)
    for s in (-1, 1): f = C.moins(f, C.capsule(P3((s * 35, 424, 139)), P3((s * 35, 405.5, 171)), 4.9 * m), r=.05)
    f = C.moins(f, C.cylindre(P3((-139.6, 268.4, 131)), P3((-139.6, 268.4, 230)), 17.5 * m, .04), C.cylindre(P3((88.7, 251.7, 131)), P3((88.7, 251.7, 230)), 18.5 * m, .04), r=.10)
    f = C.union(f, C.cylindre(P3((-139.6, 268.4, 108)), P3((-139.6, 268.4, 133)), 15 * m, .04), C.cylindre(P3((88.7, 251.7, 100)), P3((88.7, 251.7, 133)), 16 * m, .04), r=.10)
    for x, z in ((-46, 66), (65, 64)):
        f = C.union(f, C.prisme(_c(enveloppe([(x, -z, 13), (x - 17, -92, 5), (x + 17, -92, 5)], 12)), FH, 419 * m, 429 * m, .06), r=.08); f = C.moins(f, C.cylindre(P3((x, 426.2, z)), P3((x, 450, z)), 11.5 * m, .02), r=.03)
    return C.coule(f, P3((-184, 232, 40)), P3((190, 440, 200)), "MOT_RESERVOIR", triangles=1650, fin=PLAST, M=ME, pas=.05)


def bouchon():
    """bouchon du réservoir : quatre groupes de crans, bandes striées du dessus"""
    R = 33; Q = []
    for g in range(4):
        a = 90 * g + 45
        for i in range(5):
            t = a - 18 + 9 * i; Q += [(R * math.cos(math.radians(t)), R * math.sin(math.radians(t))), (31.2 * math.cos(math.radians(t + 4.5)), 31.2 * math.sin(math.radians(t + 4.5)))]
        for i in range(1, 4): t = a + 23 + 11.5 * i; Q.append((32.4 * math.cos(math.radians(t)), 32.4 * math.sin(math.radians(t))))
    M = tra(0, 0, 134 * m) @ FH; p = an(Q, [(0, 428), (0, 443.6), (1.9, 445.5)], PLAST, M) + rv([(419, 27.6), (423, 27.2), (424, 24.5), (429, 24.5)], 16, PLAST, M)
    for s in (-1, 1):
        for i in range(4): p = p + bo(-8.2 + 4.8 * i, -6.2 + 4.8 * i, s * 11, s * 29.4, 445, 446.3, PLAST, 0, M)
    return p + bo(-8, 8, -8, 8, 445, 446, PLAST, 0, M)


# ================================================================== 4. poignée du lanceur
def poignee():
    """poignée en T, col et corde, guide à collerette"""
    r2 = math.sqrt(.5); M = _M((r2, r2, 0), (-r2, r2, 0), (0, 0, 1)); M[:3, 3] = P3((-130.7, 176.3, 170)); p = an(rect(80, 21, 7.5, 0, 0, 45), [(4, 0), (0, 4), (0, 20), (4, 24)], PLAST, M)
    p = p + an([(-12, -8), (-6.5, -34), (6.5, -34), (12, -8)], [(2.5, 3), (0, 6), (0, 18), (2.5, 21)], PLAST, M)
    for s in (-1, 1): p = p + somme([bo(s * 20 - 9 + 6 * i, s * 20 - 6 + 6 * i, -6.5, 6.5, 23.6, 24.8, PLAST, 0, M) for i in range(4)])
    a = np.array((-130.7, 176.3, 182.0)) + np.array((r2, -r2, 0)) * 32; g = np.array((-93.5, 140, 168.0)); d = (a - g) / np.linalg.norm(a - g); p = p + tb([a, g + d * 4], 2.6, 6, "nylon_noir" if False else PLAST)
    return p + rv([(-14, 9), (0, 8), (3, 9.4), (6, 8.4), (6, 3.4), (0, 3.4)], 14, NOIR, rp(g, d), seuil=60)


# ================================================================== 5. filtre à air, pot, culbuteurs, cylindre
def filtre_air():
    """boîtier de filtre à air : embase d'aluminium, couvercle grenu à molette, prise d'air basse"""
    c = lambda y0, y1, r, d=0.0: cd(rect(168 - 2 * d, y1 - y0, r, -9, (y0 + y1) / 2, 45))
    p = an(c(249.5, 439.5, 10), [(5, 76), (3.5, 78), (3.5, 98.5), (0, 100), (0, 105.6), (1.2, 107)], ALU, FD) + an(c(309, 437.5, 9, 1), [(0, 106), (0, 163), (2.6, 172), (8, 177.4), (14, 178.8)], PLAST, FD, bouts=(False, True))
    p = p + an(c(251, 312, 6, 1), [(0, 106), (0, 176), (2, 180), (5, 181.4)], PLAST, FD, bouts=(False, True)) + an(cd(rect(40.4, 57, 4, 9.4, 281, 45)), [(0, 180), (0, 184), (1.6, 185.4)], PLAST, FD, bouts=(False, True)) + bo(-186.2, -184, 262, 284, -4, 23, "noir_mat")
    for z in (-60, 40): p = p + bo(-99, -80, 436, 441, z - 11, z + 11, ALU, 2)
    M = rp((-177.6, 374.7, -5.4), DROITE); return p + rv([(0, 27), (2.6, 25.6), (2.6, 21.5), (9.6, 21.3), (11.4, 19.4), (11.4, 0)], 20, PLAST, M, seuil=50) + an([(-3, -18), (3, -18), (6.5, 0), (3, 18), (-3, 18), (-6.5, 0)], [(0, 11), (0, 13), (1, 14)], PLAST, M, bouts=(False, True))


def pot():
    """carter nervuré du pot d'échappement : deux coquilles embouties serties, quatre gorges, équerre arrière ; collecteur vers la culasse ; sortie Ø 32"""
    S = adouci([(67, 252), (165, 252), (184, 270), (177, 430.5), (67, 435)], [7, 18, 14, 17, 7], 34); G_ = lambda z: [(0, z - 9), (2.8, z - 4.5), (2.8, z + 1.5), (0, z + 6)]
    p = an(S, [(9, -93), (2.4, -90), (0, -84)] + G_(-51) + G_(-15) + G_(21) + [(0, 58), (2.5, 66), (9, 70.5)], NOIR)
    o, i = rect(168.5, 187, 13, -10.7, 343.5, 45), rect(160, 178, 10, -10.7, 343.5, 45); p = p + ex(cg(o), 130.2, 135.2, NOIR, [cg(i)], M=FG) + bo(133.6, 157, 280.6, 405, -99.6, -91, NOIR, 1.4)
    k = [(67.5, 317.5), (11.5, 317.5), (.7, 327), (-10, 327.5), (-23.6, 337.7), (-29.8, 356.6), (-29.8, 380.9), (-23.6, 391.6), (-10, 396.2), (67.5, 396.2)]; p = p + an(k, [(3, -72), (0, -69), (0, -44)], NOIR, bouts=(True, False))
    return p + rv([(-6, 21), (4, 21), (6, 18.5), (9, 16), (23, 16), (23, 0)], 20, "acier_chaud", rp((165.6, 259.6, -25), SORTIE), seuil=40)


SORTIE = (.5505, -.8348, 0.0)                                                     # direction de la sortie du pot : 33,4 degrés de la verticale, vers le bas et l'extérieur (vue arrière du plan)
CULB = [(-81, -19), (-76, 23), (-56, 49), (-33, 58), (-5, 49), (16, 27), (18, -19), (-1, -46), (-21, -54), (-56, -48), (-76, -36)]


def culbuteurs():
    """couvre-culbuteurs laqué noir, plaque triangulaire du reniflard, colonnes des trois vis"""
    p = an(adouci(ch(CULB), 9, 60), [(-1.6, 370), (-1.6, 373.5), (1.6, 374.5), (3, 424), (5.4, 431.5), (10, 435.4)], NOIR, FH, bouts=(False, True))
    p = p + an(adouci(ch([(-71, -40), (-78, 28), (-20, 0), (-50, -46)]), [10, 12, 14, 10], 45), [(0, 434), (0, 439), (1.4, 440.6)], NOIR, FH, bouts=(False, True))
    for x, z in VIS_CULB: p = p + rv([(372, 10.5), (426, 9.6), (428, 8.2), (428, 0)], 12, NOIR, tra(x * m, 0, z * m) @ FH, seuil=50)
    return p


VIS_CULB = [(-46, 45), (13, 6), (-44, -49)]


def bouchon_huile():
    M = tra(-2 * m, 0, 25 * m) @ FH @ rot("Z", 24); p = rv([(426, 16), (433, 16), (433, 19), (438.6, 19), (440, 17.4), (440, 15.4), (437.6, 14.6), (437.6, 0)], 24, "gb_orange", M, seuil=50)
    return p + an([(-15.6, -3.2), (15.6, -3.2), (15.6, 3.2), (-15.6, 3.2)], [(0, 437), (0, 441.4), (1.3, 442.6)], "gb_orange", M, bouts=(False, True))


def cylindre():
    """cylindre à ailettes, culasse d'aluminium et tôle de guidage d'air"""
    p = bo(-77, 24, 240, 349, -58, 60, NOIR, 3) + bo(-74, 20, 348, 372, -52, 54, ALU, 3) + bo(16, 67, 322, 402, -43, 62, ALU, 4)
    for i in range(9): p = p + bo(22, 68, 252 + 7.6 * i, 254.2 + 7.6 * i, -46, 58, ALU)
    p = p + bo(22, 58, 244, 324, -36, 48, "alu_coule")
    for y in (322, 292): p = p + bo(-64 if y > 300 else -72, 14, y, y + 9, -60.6, -57.5, NOIR, 1.2)
    return p


# ================================================================== 6. gazole : pompe, porte-injecteur, tuyau haute pression, filtre, durites
INJ = (50.0, 8.0)                                                                 # axe du porte-injecteur (x, z)


def injection():
    """pompe d'injection au coin du carter, tuyau d'acier haute pression, porte-injecteur tenu par sa bride losange"""
    a = np.array((.55, .835, 0)); M = rp((-112, 226, 40), a, (0, 0, 1)); p = bo(-15, 15, -13, 13, 0, 24, ALU, 2, M) + rv([(23, 10), (32, 10), (32, 7), (39, 6.4), (39, 0)], 6, "gb_zingue", M, seuil=20)
    x, z = INJ; M = tra(x * m, 0, z * m) @ FH; p = p + an(enveloppe([(0, 0, 13), (0, 15.5, 8), (0, -15.5, 8)], 12), [(0, 404), (0, 408.4), (.8, 409.4)], "gb_zingue", M, bouts=(True, True)) + rv([(400, 10), (418, 10), (418, 8), (427, 8), (427, 0)], 12, "acier_usine", M)
    e = np.array((-112, 226, 40)) + a * 37; t = np.array((x, 414, z + 8)); d = np.array((-.25, -.12, 1.0)); p = p + rv([(0, 7.4), (11, 7.4), (12, 6), (12, 3)], 6, "gb_zingue", rp(t, d), seuil=20)
    f = t + d * 10; return p + tb([e, e + a * 9, (-86, 285, 70.5), (-86, 372, 70.5), (-70, 398, 71), (28, 402, 71), f + d * 12, f], 3.0, 8, "gb_zingue", R=[8, 9, 14, 14, 9, 8])


FILTRE = (-173.0, 242.0)


def filtre_gazole():
    """filtre à gazole translucide, bride et ses deux embouts"""
    x, y = FILTRE; M = tra(x * m, y * m, 0); p = rv([(48.5, 0), (48.5, 21), (51, 24.4), (75, 24.6), (75.6, 25.8), (79, 25.8), (79.6, 24.2), (107.5, 23.6), (110, 20.6), (110, 0)], 24, "teflon", M, seuil=50)
    for q in EMBOUTS: p = p + rv([(109, 5.4), (124, 5.0), (124, 0)], 10, "teflon", tra(q[0] * m, q[1] * m, 0))
    return p + rv([(86, 24.4), (86, 26.2), (96, 26.2), (96, 24.4)], 24, "gb_zingue", M) + bo(-160, -140, 226, 240, 84, 98, "gb_zingue", 1.5)


EMBOUTS = [(-165.0, 252.5), (-173.0, 233.0)]                                      # vers la pompe ; du réservoir
D_POMPE = [(-165, 252.5, 111), (-164.6, 252.5, 124), (-155, 249.5, 133.5), (-144, 245, 124), (-141, 243.5, 100), (-139.5, 242, 72), (-133, 238, 52), (-120, 232, 43)]
D_RESERVOIR = [(-173, 233, 111), (-173, 233, 127), (-162, 233.5, 143), (-140, 238, 151), (-112, 245, 153), (-72, 248.5, 152), (-50, 249, 152)]
D_RETOUR = [(24, 424, 83), (24, 424, 70), (25, 425, 50), (31, 426, 32), (45, 423, 15), (50, 422, 8)]


def durites():
    """durites de gazole : réservoir vers filtre (gainée), filtre vers pompe, retour de l'injecteur vers le réservoir ; colliers à vis à chaque bout"""
    p = fil(D_POMPE, 5.6, 9, "caoutchouc_noir") + fil(D_RESERVOIR, 6.0, 9, "caoutchouc_noir") + fil(D_RETOUR, 5.4, 9, "caoutchouc_noir")
    Q = souple(np.array(D_RESERVOIR, float) * m, .08); L = B.longueur(Q); a, b = [int(np.argmin(np.abs(Q[:, 0] / m - v) + 9e9 * (Q[:, 2] / m < 140))) for v in (-122, -78)]; p = p + balaye(allege(Q[a:b + 1], 14, 3), 9.4 * m, 12, "caoutchouc_noir")
    return p + rv([(-4, 9), (6, 9), (8, 7.4), (24, 7.4)], 12, PLAST, rp((-56, 250, 152), (.96, .28, 0)))


def colliers():
    p = Piece()
    for P, r, D in ((D_POMPE, 5.6, (10, -9)), (D_RESERVOIR, 6.0, (11, -21)), (D_RETOUR, 5.4, (10, -10))):
        Q = souple(np.array(P, float) * m, .08)
        for d in D: a, t = B.au_long(Q, d * m); p = p + _collier(r * m).T(repere(a, t, (.3, 1, .1)))
    return p


def _collier(r, l=.26, fin="visserie"):
    """collier à vis tangente, 60 triangles"""
    return revolution([(-l / 2, r * .98), (-l / 2, r + .035), (l / 2, r + .035), (l / 2, r * .98)], 14, fin) + T_boite(r - .01, r + .14, -.10, .10, -l * .55, l * .55, fin) + revolution([(-.17, 0), (-.17, .075), (.20, .075), (.20, 0)], 6, fin, seuil=20).T(repere((r + .09, 0, 0), (0, 1, 0)))


def T_boite(x0, x1, y0, y1, z0, z1, fin): return bo(x0 / m, x1 / m, y0 / m, y1 / m, z0 / m, z1 / m, fin)


# ================================================================== 7. commandes, démarreur, anneau
PLAQUE = [(-50, 148), (-28, 149), (-22, 138), (38, 138), (62, 139), (64, 131), (45, 116), (41, 104), (53, 94), (53, 68), (40, 65), (24, 57), (-24, 56), (-32, 64), (-49, 70), (-51, 90)]


def commandes():
    """plaque des commandes : levier de régime et son arc, ressort, électro-aimant d'arrêt qui tire le levier par un câble court"""
    p = bl(cd(adouci(PLAQUE, 3.5, 60)), 145, 148, .7, "gb_zingue", M=FD); v = (10.8, 101.5)
    p = p + bl(cd(enveloppe([(*v, 9), (27, 74, 6.5)], 12)), 150.4, 153.4, .6, "gb_zingue", M=FD) + bl(cd(enveloppe([(*v, 7), (-20, 128, 5)], 10)), 154.6, 157.2, .5, "gb_zingue", M=FD) + rv([(147, 8), (150.6, 8), (150.6, 6.4), (160, 6.4), (161, 5), (161, 0)], 10, "gb_zingue", tra(0, v[1] * m, v[0] * m) @ FD, seuil=30)
    # électro-aimant d'arrêt, équerre, noyau et câble
    M = rp((-163, 92, -50), AVANT, HAUT); p = p + rv([(0, 0), (0, 12.6), (1.4, 14), (42, 14), (43.4, 12.6), (43.4, 5), (50, 5), (50, 0)], 18, "gb_sombre", M, seuil=50) + bo(-161, -146, 76, 108, -8.4, -5.8, "gb_zingue", .6)
    p = p + rv([(-9, 0), (-9, 6), (0, 6.6)], 10, PLAST, M) + tb([(-163, 92, -1), (-163, 90, 12), (-160, 78, 24), (-156, 75.5, 27)], 1.7, 6, "acier_usine", R=[9, 6]) + rv([(-4, 0), (-4, 4.6), (5, 4.6), (5, 0)], 8, "cuivre", rp((-155, 74, 27), DROITE))
    # vis butée de vitesse et ressort de régulateur
    p = p + rv([(-13, 0), (-13, 4), (11, 4), (11, 0)], 6, "gb_zingue", rp((-152, 62, 40), HAUT), seuil=20) + tb([(-156, 128, -20), (-157, 133, -8), (-157, 139, 20), (-154, 140, 36)], 2.6, 6, "acier_usine", R=6)
    return p


DEM = (121.0, 197.0); SOL = (153.5, 158.0)                                        # axes du démarreur et de son solénoïde (x, y)
BORNE_DEM = (153.5, 169.0, -8.0)                                                  # borne du câble rouge de la batterie, sur le solénoïde


def demarreur():
    """démarreur électrique 24 V : nez dans le lobe de la volute, corps, flasque arrière et ses deux tirants, solénoïde à bornes de cuivre"""
    M, S = tra(DEM[0] * m, DEM[1] * m, 0), tra(SOL[0] * m, SOL[1] * m, 0)
    p = rv([(75, 34), (66, 35), (62, 32.6), (48, 32.6)][::-1], 24, ALU, M, seuil=50) + rv([(-40, 31.4), (-39, 32), (49, 32), (50, 31.4)], 24, NOIR, M) + rv([(-64, 0), (-64, 10), (-61, 12), (-59, 27), (-54, 31), (-39, 31.6)], 24, ALU, M, seuil=40)
    p = p + rv([(1, 0), (1, 18), (2.5, 19.4), (58, 19.4), (59, 18), (64, 16.5), (74, 15)], 18, "gb_zingue", S) + rv([(-7, 0), (-7, 14.6), (-5.6, 16.4), (2, 17)], 16, PLAST, S, seuil=40) + bo(118, 158, 150, 186, 60, 74, ALU, 3)
    for y in (169, 147): p = p + rv([(-22, 0), (-22, 3.7), (-6, 3.9)], 8, "cuivre", tra(153.5 * m, y * m, 0)) + rv([(-14, 0), (-14, 6.4), (-8, 6.4)], 6, "visserie", tra(153.5 * m, y * m, 0), seuil=20)
    return p + bl(enveloppe([(153.5, 147, 6), (143, 170, 5)], 8), -11.6, -8.6, .4, "cuivre") + somme([rv([(-66, 0), (-66, 3.8), (-56, 3.8)], 6, "visserie", tra((DEM[0] + s * 20) * m, (DEM[1] + s * 16) * m, 0), seuil=20) for s in (-1, 1)])


def anneau():
    """anneau de levage de 4 mm, plié en équerre sur la culasse"""
    c = (54.8, 454.7); C_ = [(39, 414)] + [(71, 414)] + [(c[0] + 16.4 * math.cos(t), c[1] + 16.4 * math.sin(t)) for t in np.linspace(0, PI, 13)]; h = [(c[0] + 8 * math.cos(2 * PI * i / 14), c[1] + 8 * math.sin(2 * PI * i / 14)) for i in range(14)]
    return bl(C_, 52, 56, .8, "gb_zingue", .8, [h]) + bo(39, 71, 410, 414.6, 40, 56, "gb_zingue", .8)


# ================================================================== 8. visserie du moteur
def visserie():
    p = Piece(); r = 99.4
    p = p + pose(v_creuse(6), [((r * math.cos(a), AX + r * math.sin(a), 132.6), AVANT) for a in (PI / 4, 3 * PI / 4, 5 * PI / 4, 7 * PI / 4)])
    p = p + pose(v_creuse(7), [((-93, 12.4, 79.2), AVANT), ((72.3, 12.4, 79.2), AVANT), ((-155.5, 199.7, 79.4), AVANT), ((136, 164, 103.2), AVANT)])
    for q, z in (((-139.6, 268.4), 133), ((88.7, 251.7), 133)): p = p + rv([(0, 13), (2, 13), (2.6, 11.8)], 16, VIS, tra(q[0] * m, q[1] * m, z * m)) + v_creuse(8).T(tra(q[0] * m, q[1] * m, (z + 2.4) * m))
    for x, z in ((-46, 66), (65, 64)): p = p + rv([(0, 10.8), (1.8, 10.8), (1.8, 8)], 14, VIS, rp((x, 426, z), HAUT)) + v_bride(8, tige=6).T(rp((x, 427.6, z), HAUT))
    p = p + pose(v_bride(8), [((x, 428, z), HAUT) for x, z in VIS_CULB]) + pose(v_creuse(5, n=8), [((-67, 440.4, -31), HAUT), ((-67.5, 440.4, 17), HAUT), ((-34, 440.4, -5), HAUT)])
    p = p + pose(v_bride(7, tige=4), [((INJ[0], 409.2, INJ[1] + s * 15.5), HAUT) for s in (-1, 1)]) + pose(v_creuse(6, n=8), [((145.7, y, -99.4), ARRIERE) for y in (388, 296)] + [((-13.3, 381, -71.8), ARRIERE), ((15, 332.3, -71.8), ARRIERE)])
    p = p + pose(v_petite(8), [((x, y, -92.6), ARRIERE) for x, y in ((29, 212), (-26, 225), (-73, 228), (-113, 221), (-130, 179), (-130, 140), (-120, 76), (115, 80), (113, 134), (62, 189))])
    p = p + pose(v_petite(5), [((-150, 188, 12.9), DROITE), ((-150, 143, 12.9), DROITE), ((-147.8, 140, -40), DROITE), ((-147.8, 132, 55), DROITE), ((-147.8, 62, 13), DROITE), ((-147.8, 80, -42), DROITE)])
    return p


def pieces():
    L = []

    def a(p, nom, libelle, ref, ecl, os_="MOTEUR", E=ME, **k):
        if isinstance(p, Piece): s = getattr(p, "sens", False); p = p.T(E) if E is not None else p; p.sens = s
        L.append(dict(p=p, nom=nom, os_=os_, libelle=libelle, ref=ref, eclate=ecl, atlas="N", **k))
    a(carter(), "MOT_CARTER", "Carter moteur en aluminium moulé : porte le vilebrequin et l'huile, posé par ses quatre pieds", "[M] [P] [E]", (0, 0, 0))
    a(bouchons_carter(), "MOT_BOUCHONS_CARTER", "Bouchons de vidange d'huile et jauge de niveau", "[M] [E]", (0, -3, 0))
    a(volute(), "MOT_VOLUTE", "Volute du ventilateur : guide l'air frais du volant vers les ailettes du cylindre", "[M] [P]", (0, 0, 8))
    a(ventilateur(), "MOT_VENTILO", "Volant moteur à aubes : ventilateur de refroidissement entraîné par le vilebrequin", "[M] [E]", (0, 0, 12), os_="VENTILO")
    a(lanceur(), "MOT_LANCEUR", "Lanceur à rappel : capot percé de fentes par où entre l'air de refroidissement", "[M] [P]", (0, 0, 18), ouvert=1)
    a(reservoir(), "MOT_RESERVOIR", "Réservoir de gazole de 4,3 litres en polyéthylène noir", "[M] [P]", (0, 12, 6), E=None)
    a(bouchon(), "MOT_BOUCHON_RESERVOIR", "Bouchon cranté du réservoir de gazole", "[M] [P]", (0, 18, 6), ouvert=1)
    a(poignee(), "MOT_POIGNEE_LANCEUR", "Poignée en T et corde du lanceur : démarrage à la main de secours", "[M] [P]", (-6, 0, 22), ouvert=1)
    a(filtre_air(), "MOT_FILTRE_AIR", "Filtre à air : embase d'aluminium et couvercle à molette", "[M] [P]", (-14, 4, 0), ouvert=1)
    a(pot(), "MOT_POT", "Carter nervuré du pot d'échappement, collecteur et sortie", "[M] [P] [E]", (14, 4, 0), ouvert=1)
    a(culbuteurs(), "MOT_CULBUTEURS", "Couvre-culbuteurs et plaque du reniflard", "[M] [P]", (0, 10, 0), ouvert=1)
    a(bouchon_huile(), "MOT_BOUCHON_HUILE", "Bouchon orange de remplissage d'huile", "[P]", (0, 13, 0), ouvert=1)
    a(cylindre(), "MOT_CYLINDRE", "Cylindre à ailettes, culasse et tôle de guidage d'air", "[M] [E]", (0, 5, 0))
    a(injection(), "MOT_INJECTION", "Pompe d'injection, tuyau d'acier haute pression et porte-injecteur", "[P] [E]", (-3, 9, 2), ouvert=1)
    a(filtre_gazole(), "MOT_FILTRE_GAZOLE", "Filtre à gazole entre le réservoir et la pompe", "[M] [P]", (-9, 0, 6), ouvert=1)
    a(durites(), "MOT_DURITES", "Durites de gazole : réservoir vers filtre, filtre vers pompe, retour de l'injecteur vers le réservoir", "[P] [E]", (-6, 2, 8), ouvert=1)
    a(colliers(), "MOT_COLLIERS", "Colliers à vis des durites de gazole", "[P]", (-6, 3, 8), ouvert=1, niv=2)
    a(commandes(), "MOT_COMMANDES", "Plaque des commandes : levier de régime et électro-aimant d'arrêt du moteur", "[M] [E]", (-10, 0, 0), ouvert=1)
    a(demarreur(), "MOT_DEMARREUR", "Démarreur électrique 24 V et son solénoïde", "[M] [E]", (10, 0, -4), ouvert=1)
    a(anneau(), "MOT_ANNEAU", "Anneau de levage du moteur", "[M] [P]", (0, 14, 0))
    a(visserie(), "MOT_VIS", "Visserie du moteur", "[M] [P] [E]", (0, 0, 24), ouvert=1, niv=1)
    return L
