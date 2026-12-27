# -*- coding: utf-8 -*-
"""Trappes du train avant du TBM 960 et leur commande (module trappes, atlas S).

Reperes de travail :
  porte FERMEE, (u, v, a) : u = distance a la ligne de charniere vers le milieu, v = hauteur au-dessus de la peau exterieure (vers l'interieur du puits), a = axe de l'avion ;
     pt(c, u, v, a) donne le point H, c = +1 trappe gauche, -1 trappe droite ; tout ce qui appartient a une porte est ensuite ouvert par K.m_porte(c, K.ouverture(c)) ;
  cadre(c, a, ordre) : repere rectiligne pose sur l'axe de charniere, pour la quincaillerie ;
  arbre : (dy, da, x), origine sur K.ARBRE, trappes ouvertes.
Formes relevees sur : 3l95vt et ses agrandissements 07_qvp61u, 09_70ynwe, 10_abylut (TBM 960 de 2024, avant des portes : crochet, vis dorees, nez a alveoles, latte en L et joint rouge) [P] ;
  z1ljcq, kg2lec, kccrtt, kf8zad (interieur d'un TBM 900 : lattes vissees, charnieres, ferrure, bielles) [V] ; doorshaft1/2, hinges, hinge_fit (pieces reelles de TBM 700) [C] ; vues exterieures de F-HAHF, F-HBNV, N960PG [P] ;
  puits_ar_1872, puits_ar_1899 et porte_g_ext_1820 (video d'un 960, bout arriere dedans et dehors ; ces images sont etirees de 1,4237 en hauteur, il faut diviser les y par ce nombre avant de mesurer) [V]."""
import math
import numpy as np
from mathutils.geometry import delaunay_2d_cdt
from geo import *
from formes import *
import cotes_train as K
from peau_ventre import y_peau, normale_peau
import fonte as S
import atlas as AT

A0, A9 = K.A_AVANT, K.A_ARRIERE                                               # A9 : bout arriere de la vraie trappe ; il sert encore a placer les charnieres
A_BOUT = K.A_PUITS_AR + .12                                                    # bout arriere de la trappe du jeu : droite, a fleur du ventre, longue de 1,221 m, a 3 mm de la cloison (demande du joueur ; la vraie s'arrete 5,6 in plus tot, son bout plie vers le bas)
_f = [tuple(A0 - (A0 - A9) * f for f in h) for h in K.CHARNIERES]; _m = sum(_f[1]) / 2; CH = [(A0, A0 - 2.50), (_m + 1.525, _m - 1.525), (_f[2][1] + 2.97, _f[2][1] - .08)]             # bouts avant et arriere des trois charnieres, dans l'etendue des cotes communes mais plus courtes qu'elle : 2,5 in devant, 3,05 in au milieu et derriere [P] [V] [C]
COTES = ((1, "G"), (-1, "D"))
R_COIN = .72                                                                  # coin arriere exterieur, concentrique au coin rond de l'ouverture du ventre (rayon 0,80, cotes_fuselage.R_PUITS) : le joint reste ouvert de 1 a 3 mm tout le long
LEVRE, PEAU, JEU = .14, .100, .012                                            # levre mince des panneaux, dont peau noire [P] ; demi-jeu entre les deux bords libres : une ligne fine et sombre porte fermee [P] officiel_TBM960_Sirocco_dessous
VAGUE, MARGE_G = .070, .19                                                     # gaufrage du nez : demi-hauteur des vagues [E], marge plate du cote du bord avant, comptee sur la rampe [P]
biais = lambda u: .15 - .25 * (4.6 - u) / 2.9                                 # la crete avant est un peu de biais : a 1,97 du bord avant cote charniere, a 1,72 cote bord libre (moyenne des deux portes) [P]
CREUX_PHARE = [52.4, 56.5, 60.2, 62.6, 66.4], [.72, .585, .585, .645, .72]      # trappe gauche : le phare rentre passe a 0,63 de la peau (module phare), le plateau s'y abaisse en pente douce ; la photo ne montre pas ce creux
BLANC, NOIR, ROUGE, LAQUE, BRUNI, SOMBRE = "soute_blanc", "ventre_noir", "silicone_orange", "noir_brillant", "acier_chaud", "joint_fond"
xch = K.x_charniere


# ------------------------------------------------------------------ reperes
def pt(c, u, v, a): x = c * (xch(a) - u); return np.array([x, y_peau(x, a) + v, a])


def axe(c, a): p, d = K._charniere(c); return p + (a - p[2]) / d[2] * d, d


def cadre(c, a, ordre="UVD"):
    """Repere de la charniere a l'abscisse a, porte fermee : U vers le bord libre, V vers l'interieur du puits, D vers l'avant le long de l'axe ; 'ordre' choisit les axes X, Y, Z locaux."""
    o, d = axe(c, a); U = np.array([-c, 0, 0.0]); U = norme(U - (U @ d) * d); B = dict(U=U, V=-c * np.cross(d, U), D=d); M = np.eye(4)
    for i, q in enumerate(ordre): M[:3, i] = B[q]
    M[:3, 3] = o; return M


def ouvre(c): return K.m_porte(c, K.ouverture(c))


def le_long(c, a): return (a - A0) / axe(c, A0)[1][2]                         # distance le long de l'axe depuis le bord avant


M_ARBRE = np.eye(4); M_ARBRE[:3, :3] = [[0, 0, 1], [1, 0, 0], [0, 1, 0]]; M_ARBRE[:3, 3] = K.ARBRE      # (dy, da, x) -> H


def pose(p, c, a, ordre="UDV", at=(0, 0, 0), ouverte=True):
    """Place une piece decrite dans le repere de charniere a l'abscisse a ; ouverte : elle suit la porte, sinon elle reste fixe."""
    M = cadre(c, a, ordre) @ tra(*at); return p.T(ouvre(c) @ M if ouverte else M)


_EA = np.arange(45.0, 93.6, .5); _EV = np.array([y_peau(xch(-a) - .3, -a) - axe(1, -a)[0][1] for a in _EA])          # hauteur de la peau par rapport a l'axe de charniere, qui est droit alors que le ventre est bombe : -0,28 in au milieu, +0,38 tout a l'arriere
def ecart(a): return float(np.interp(-a, _EA, _EV))


def pose_peau(p, c, a, ordre="UDV", at=(0, 0, 0), u0=None, u1=None):
    """Comme pose, pour une piece vissee sur la porte : elle est posee sur la peau et non sur l'axe. Entre u0 et u1 (distances a l'axe) elle passe de l'un a l'autre : les noeuds restent sur l'axe, la lame est a fleur."""
    q = p.T(cadre(c, a, ordre) @ tra(*at)); U = np.array([xch(z) for z in q.v[:, 2]]) - c * q.v[:, 0]; t = np.ones(len(U)) if u0 is None else np.clip((U - u0) / (u1 - u0), 0, 1); q.v[:, 1] += t * t * (3 - 2 * t) * np.interp(-q.v[:, 2], _EA, _EV); return q.T(ouvre(c))


def couche(p, c):
    """Piece decrite en (u, v, a), porte fermee : posee sur la peau, puis ouverte avec la porte."""
    q = p.T(np.diag([-1.0 if c > 0 else 1.0, 1, 1, 1])); q.v = np.array([pt(c, *w) for w in p.v]); return q.T(ouvre(c))


def peint(p, test, fin):
    """Change la finition des faces dont le centre verifie test(x, y, z), dans le repere courant de la piece."""
    p.m = [fin if test(*p.v[list(f)].mean(0)) else m for f, m in zip(p.f, p.m)]; return p


# ------------------------------------------------------------------ surfaces en files de sommets
def couture(A, B, Q):
    """Triangles entre deux files d'indices A et B parcourues dans le meme sens ; Q : positions planes (diagonale la plus courte)."""
    i = j = 0; T = []; d = lambda p, q: math.dist(Q[p], Q[q])
    while i < len(A) - 1 or j < len(B) - 1:
        if j == len(B) - 1 or (i < len(A) - 1 and d(A[i + 1], B[j]) <= d(A[i], B[j + 1])): T.append((A[i], A[i + 1], B[j])); i += 1
        else: T.append((A[i], B[j + 1], B[j])); j += 1
    return T


def voile(sections, fin, fin_bouts=None, dec=0.0):
    """Volume ferme qui passe par des sections de meme nombre de sommets (tableaux (n, 3))."""
    Q = np.array(sections, float); m, n = Q.shape[:2]; per = np.hstack([np.zeros((m, 1)), np.cumsum(np.linalg.norm(np.roll(Q, -1, 1) - Q, axis=2), axis=1)]); lg = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q.mean(1), axis=0), axis=1))]; F, UV = [], []; bloc_, deb = 0, 0.0
    for i in range(m - 1):
        if lg[i + 1] - deb > 10.5 and i: bloc_ += 1; deb = lg[i]
        for j in range(n):
            k = (j + 1) % n; F.append((i * n + j, i * n + k, (i + 1) * n + k, (i + 1) * n + j)); d_ = dec + 60 * bloc_
            UV.append([(d_ + per[i][j], lg[i] - deb), (d_ + per[i][j + 1], lg[i] - deb), (d_ + per[i + 1][j + 1], lg[i + 1] - deb), (d_ + per[i + 1][j], lg[i + 1] - deb)])
    for i, s in ((0, -1), (m - 1, 1)):
        q = [i * n + j for j in range(n)][::s]; c = Q[i].mean(0); e = norme(Q[i][1] - Q[i][0]); g = norme(np.cross(Q[i][1] - Q[i][0], Q[i][n // 2] - Q[i][0])); f = np.cross(g, e)
        F.append(tuple(q)); UV.append([(dec + 700 + 60 * s + (Q[i][t % n] - c) @ e, (Q[i][t % n] - c) @ f) for t in q])
    P = Q.reshape(-1, 3); vol = sum(np.dot(P[f[0]], np.cross(P[f[i]], P[f[i + 1]])) for f in F for i in range(1, len(f) - 1))
    if vol < 0: F, UV = [f[::-1] for f in F], [q[::-1] for q in UV]
    return Piece().ajoute(P, F, UV, [fin] * (len(F) - 2) + [fin_bouts or fin] * 2)


# ------------------------------------------------------------------ panneau de porte
def profil_porte(c, a):
    """Section de l'interieur a l'abscisse a : pied et arete de la rampe cote charniere (u), hauteur du plateau, hauteur pres de la ferrure, puis distance AU MILIEU de l'avion du pied et de l'arete de la rampe du bord libre.
    Releve d'un seul ajustement sur les deux portes du 960, angles d'ouverture inconnus et vignette de remorquage pour mire : plateau a 0,72, levre large de 1,0 devant, arete qui s'ecarte du bord vers l'arriere [P] ; derriere 80,7, l'arete revient a 1,1 du bord [V]."""
    t = min(max((-a - 66.68) / .82, 0.0), max((71.8 + a) / .82, 0.0), 1.0); s = t * t * (3 - 2 * t); r0 = 1.76 if a > -69 else 1.95; f1, r1 = 1.15 - .10 * s, r0 - (r0 - 1.16) * s          # le plateau avance vers la charniere au droit de la ferrure, par un bord en S [V]
    i = lambda X, Y: float(np.interp(-a, X, Y)); h = i(*CREUX_PHARE) if c > 0 else .72; hf = h + (max(h, K.BIELLE_PORTE[c]["v"] - .72) - h) * s      # le relief sous la ferrure depend de la hauteur de l'accroche dans les cotes communes
    return f1, r1, h, float(hf), i([46.1, 53.0, 63.0, 71.0], [1.06, .93, .86, .69]), i([46.9, 51.0, 57.0, 63.0, 80.70, 82.45], [1.47, 1.45, 1.57, 1.70, 1.74, 1.10])


def porte(c):
    """Panneau d'un seul tenant : peau exterieure lisse a fleur du ventre, levre mince a bords ronds, plateau a pans inclines, nez a alveoles, passages des charnieres."""
    m1, m2, q1, q2 = CH[1][0] + .025, CH[1][1] - .025, CH[2][0] + .025, CH[2][1] - .025; b = lambda x: A0 - x

    def passage(a1, a2, p=0.0):                                                                                  # encoche de la charniere ; deux crans, aussi hauts que les jours entre les noeuds, laissent passer les bouts de l'axe [V]
        return [(a1 + .24, .03, a1 + .19, 1, 0), (a1 + .12, .30, a1 + .19, 1, 0), (a1 + .03, .30, a1, 1, 0), (a1 - .055, .795 - p, a1, 1, 0), (a1 - .18, .975 - p, None, 1, 0), (a2 + .18, .975 - p, None, 1, 0), (a2 + .055, .795 - p, a2, 1, 0), (a2 - .03, .30, a2, 1, 0), (a2 - .12, .30, a2 - .19, 1, 0), (a2 - .24, .03, a2 - .19, 1, 1)]
    # files transversales : (abscisse, u du bord cote charniere, abscisse de ce bord, part de hauteur du plateau, file entiere ou limitee a la bande de charniere)
    L = [(b(.06), .21, None, 0, 1), (b(1.14), .21, None, 0, 1), (b(1.19), .21, None, .040, 1), (b(1.80), .21, None, .968, 1), (b(1.87), .21, None, 1, 1), (-47.60, .21, -47.65, 1, 0), (-47.70, .03, -47.65, 1, 0)]
    L += [(a, .03, None, 1, 1) for a in (-52.4, -56.5, -60.2, -62.6)] + passage(m1, m2) + [(a, .03, None, 1, 1) for a in (-67.10, -67.32, -67.5, -71.0, -71.25, -71.5, -71.8, -76.6, -80.70)]
    g3 = passage(q1, q2, .04); coin = [(R_COIN * (1 - math.sin(math.radians(t))), .03 + R_COIN * (1 - math.cos(math.radians(t)))) for t in (13, 26, 39, 52, 65, 78)]; uc = lambda e: .03 + R_COIN - math.sqrt(max(R_COIN ** 2 - max(R_COIN - e, 0.0) ** 2, 0.0))
    L += g3[:5] + [(-82.66, .935, None, 1, 1)] + g3[5:] + sorted([(A_BOUT + e, uc(e), None, g, 1) for e, g in ((.80, 1), (.74, .9), (.48, .1), (.42, 0), (0, 0))] + [(A_BOUT + e, u, None, 0, 0) for e, u in coin], key=lambda q: -q[0])          # la rampe arriere est raide et courte [V] ; coin rond
    nl, NC = len(L), 15; der = nl - 1; PL = [i for i, q in enumerate(L) if q[4]]; sommets, G = [], {}                # G[(file, colonne)] : indice

    def som(cle, u, a, v): G[cle] = len(sommets); sommets.append((u, a, v))
    for i, (a, u0, a_, g, plein) in enumerate(L):
        f1, r_, h, hf, x1, x2 = profil_porte(c, a); uf = xch(a) - JEU; e2, p2 = xch(a) - x2, xch(a) - x1; H = h - LEVRE; Hf = hf - LEVRE; s1 = .05 / (r_ - f1); s2, s3 = .03 / (p2 - e2), .025 / (p2 - e2)          # du cote du bord libre, l'arete et le pied sont vifs [P]
        S_ = max(.55, u0 + .055); T_ = (u0 + S_) / 2
        u = [u0, T_, S_, f1 - .07, f1 + .05, r_ - .05, r_ + .07, 2.95, 3.65, e2 - .045, e2 + .03, p2 - .025, p2 + .035, uf - .13, uf]; hh = [0, 0, 0, 0, s1 * Hf, (1 - s1) * Hf, Hf, Hf, H, H, (1 - s2) * H, s3 * H, 0, 0, 0]
        for k in range(NC if plein else 3):
            uk, ak = u[k], a_ if k == 0 and a_ is not None else a
            if k == 14: ak += -.13 if i == 0 else .15 if i == der else 0                                  # coins du bord libre
            if i in (3, 4) and 5 <= k <= 10: ak += biais(uk)
            som((i, k), uk, ak, LEVRE + min(hh[k], g * (Hf if k < 8 else H)))
    bord = [G[(0, k)] for k in range(NC)] + [G[(i, 14)] for i in PL[1:]] + [G[(der, k)] for k in range(13, -1, -1)] + [G[(i, 0)] for i in range(nl - 2, 0, -1)]
    # gaufrage mou de la rampe avant : vagues couchees dans la largeur de la porte, au pas moyen de 0,375 (autocorrelation de la photo d'un 960, 3l95vt), festonnees et inegales, marge plate de 0,2 du cote du bord avant [P] ; hauteur des vagues estimee [E]
    ia = 2; tour = [G[(ia, k)] for k in range(4, 12)] + [G[(ia + 1, k)] for k in range(10, 4, -1)]; a2, a3 = L[ia][0], L[ia + 1][0]; v2, v3 = sommets[G[(ia, 7)]][2], sommets[G[(ia + 1, 7)]][2]; sl = math.hypot(a2 - a3, v3 - v2); pente = ((v3 - v2) / sl, (a2 - a3) / sl)
    C2 = np.array([(sl * (n > 7), sommets[j][0]) for n, j in enumerate(tour)]); tour, C2 = (tour, C2) if aire(C2) > 0 else (tour[::-1], C2[::-1]); E2 = np.roll(C2, -1, 0) - C2; E2 /= np.linalg.norm(E2, axis=1, keepdims=True)
    marge = lambda x, y: float(np.min(E2[:, 0] * (y - C2[:, 1]) - E2[:, 1] * (x - C2[:, 0]))); pas = .375; pts, nt = [], len(tour)

    def point(x, y, d):                                                                                   # sommet du relief, unique ; None trop pres du bord de la rampe
        e = marge(x, y); deja = [k for k, q in enumerate(pts) if math.dist(q[:2], (x, y)) < .01]
        if e <= .034: return None
        if not deja: deja = [len(pts)]; pts.append((x, y, d * min(1.0, (e - .02) / .16)))
        return nt + deja[0]
    for j in range(int((C2[:, 1].max() - C2[:, 1].min()) / pas) + 1):
        h1, h2, h3 = (math.sin(12.9 * j + 4.1 * k + 2.3 * (c > 0)) for k in (1, 2, 3))              # hasard fige : hauteur, decalage et festons propres a chaque vague
        for m in range(10):                                                                           # d'un bord a l'autre de la rampe ; six files par vague
            x = MARGE_G + (sl - .045 - MARGE_G) * m / 9; w = min(1.0, .15 + m / 2.2) * (1 + .20 * h1) * (.74 + .26 * math.cos(2 * math.pi * x / .29 + 2.2 * h3)); y = C2[:, 1].min() + .06 + (j + .10 * h2) * pas + .036 * math.sin(2 * math.pi * x / .235 + 1.7 * h1) + .03 * math.sin(2 * math.pi * x / .62 + 3 * h2)
            for n, q in enumerate((-1.0, -.55, .45, .90, .45, -.55)): point(x, y + n * pas / 6, VAGUE * w * q)
    base = len(sommets); sommets += [np.array([y, a2 - x * pente[1] + x / sl * biais(y), v2 + x * pente[0]]) - q * np.array([0, pente[0], pente[1]]) for x, y, q in pts]; no_ = tour + list(range(base, base + len(pts)))
    r_ = delaunay_2d_cdt([tuple(map(float, q)) for q in C2] + [(float(x), float(y)) for x, y, _ in pts], [], [list(range(nt))], 1, 1e-6); NID = [tuple(no_[r_[3][j][0]] for j in f)[::-1] for f in r_[2]]
    Q = np.array(sommets); ns = len(Q); plan = Q[:, :2]; F = list(NID)
    for i in range(nl - 1):                                                                              # bande de charniere, toutes les files
        for k in (0, 1): F.append((G[(i, k)], G[(i, k + 1)], G[(i + 1, k + 1)], G[(i + 1, k)]))
    for i, j in zip(PL[:-1], PL[1:]):                                                                     # corps du panneau, entre files entieres
        F += couture([G[(r, 2)] for r in range(i, j + 1)], [G[(i, 3)], G[(j, 3)]], plan)
        for k in range(3, NC - 1):
            q = (G[(i, k)], G[(i, k + 1)], G[(j, k + 1)], G[(j, k)])
            if i == ia and 4 <= k <= 10:                                                                    # la rampe avant est au nid d'abeilles ; il reste le triangle de chaque onglet
                if k in (4, 10): F.append((q[0], q[2], q[3]) if k == 4 else (q[1], q[2], q[3]))
                continue
            coin = 0 if 3 <= k < 6 else 1 if 9 <= k < 12 else None; avant = 1 <= i <= 3; arriere = der - 4 <= i < der - 1
            if coin is not None and (avant or arriere): F += [(q[0], q[1], q[2]), (q[0], q[2], q[3])] if (coin == 0) == avant else [(q[0], q[1], q[3]), (q[1], q[2], q[3])]
            else: F.append(q)
    # contour rentre : les faces s'arretent la, le chant porte les arrondis
    B2 = [tuple(Q[j, :2]) for j in bord]; rentre_ = lambda d: np.array(rentre(B2, d)) if aire(B2) > 0 else np.array(rentre(B2[::-1], d))[::-1]; I1, I2, I3 = rentre_(.020), rentre_(.030), rentre_(.009); P = lambda u, a, v: pt(c, u, v, a)
    W, We = Q.copy(), Q.copy()
    for j, q, e in zip(bord, I1, I2): W[j, :2] = q; We[j, :2] = e
    ile = lambda a: int(np.searchsorted([52.45, 62.65, 71.85, 80.75] if c > 0 else [57.05, 61.75, 71.85, 80.75], -a)); piece = Piece()

    def deroule(u, a):
        """Place dans la texture d'un point de la face interieure : les rampes y gardent leur vraie longueur."""
        f1, r1, h, hf, x1, x2 = profil_porte(c, a); q = lambda l, dz: (math.hypot(l, dz) / l - 1); w1, w2, z = r1 - f1, x2 - x1, h - LEVRE; lim = lambda t, l: min(max(t, 0.0), l)
        return u + q(w2, z) * lim(u - (xch(a) - x2), w2) - q(w1, z) * lim(r1 - u, w1), q(.60, z) * lim(1.80 - (A0 - a), .60) - q(.38, z) * lim(A_BOUT + .80 - a, .38)

    def nappe(F, V, fin, dec, W, plat=False):
        T = {j: (W[j, 0], 0.0) if plat else deroule(W[j, 0], W[j, 1]) for f in F for j in f}; UV = [[(T[j][0] + 60 * ile(np.mean([W[t, 1] for t in f])), dec - W[j, 1] - T[j][1]) for j in f] for f in F]; u_ = sorted({j for f in F for j in f}); n_ = {j: i for i, j in enumerate(u_)}; return [V[j] for j in u_], [[n_[j] for j in f] for f in F], UV, fin
    V = [P(*W[j]) for j in range(ns)]; piece.ajoute(*nappe(F, V, ["nez_laque"] * len(NID) + [BLANC] * (len(F) - len(NID)), 0, W))
    # peau exterieure : memes bords, trois files suffisent au milieu
    Fe = []; cols = lambda i: list(range(3, NC)) if i in (0, der) else [3, 8, 14]; Ve = [P(We[j, 0], We[j, 1], 0.0) for j in range(ns)]
    for i in range(nl - 1): g0, g1 = ([G[(r, k)] for k in ((0, 1, 2) if r in (0, der) else (0, 2))] for r in (i, i + 1)); Fe += couture(g0, g1, plan) if len(g0) != len(g1) else [(g0[0], g0[1], g1[1], g1[0])]
    for i, j in zip(PL[:-1], PL[1:]):
        Fe += couture([G[(r, 2)] for r in range(i, j + 1)], [G[(i, 3)], G[(j, 3)]], plan); d0, d1 = [G[(i, k)] for k in cols(i)], [G[(j, k)] for k in cols(j)]
        Fe += couture(d0, d1, plan) if len(d0) != len(d1) else [(d0[n], d0[n + 1], d1[n + 1], d1[n]) for n in range(len(d0) - 1)]
    piece.ajoute(*nappe(Fe, Ve, NOIR, 200, We, True))
    # chant : bord exterieur arrondi en deux pans, peau noire, ame blanche, bord interieur casse ; du cote de la charniere tout est sombre, on le voit de dehors par la fente
    m = len(bord); an = [[Ve[j] for j in bord], [P(u, a, .009) for u, a in I3]] + [[P(*Q[j, :2], h) for j in bord] for h in (.030, PEAU, LEVRE - .020)] + [[V[j] for j in bord]]; dz = [0, .023, .046, .046 + PEAU - .030, .046 + LEVRE - .050, .046 + LEVRE - .022]
    charn = {G[(i, 0)] for i in range(nl)}; Fc, Uc, Mc = [], [], []; arc, dec = 0.0, 3000.0
    for i in range(m):
        j = (i + 1) % m; l = max(math.dist(an[2][i], an[2][j]), 1e-4)
        if arc > 9.5 or (l > 9 and arc > 0): arc = 0.0; dec += 40.0
        for r in range(5): Fc.append((r * m + i, r * m + j, (r + 1) * m + j, (r + 1) * m + i)); Uc.append([(dec + arc, dz[r]), (dec + arc + l, dz[r]), (dec + arc + l, dz[r + 1]), (dec + arc, dz[r + 1])]); Mc.append(NOIR if r < 3 else SOMBRE if {bord[i], bord[j]} <= charn else BLANC)
        arc += l
    piece.ajoute(np.vstack([np.array(q) for q in an]), Fc, Uc, Mc)
    q = lisse(piece.T(ouvre(c)), 40); q.nid = [K._pt(ouvre(c), V[j]) for j in range(base, base + len(pts))]; return q


def panneau(c, nom):
    """Objet du panneau. Le nid d'abeilles est tout en rondeurs : aucune de ses aretes n'est vive, meme au creux des cuvettes les plus profondes."""
    p = porte(c); o = objet(p, nom); me = o.data; D = np.array(p.nid); k = [bool((np.abs(D - np.array([v.co[0], v.co[2], -v.co[1]]) / IN).max(1) < .002).any()) for v in me.vertices]
    for e in me.edges:
        if e.use_edge_sharp and (k[e.vertices[0]] or k[e.vertices[1]]): e.use_edge_sharp = False
    return normales_peau(o, c)


def normales_peau(o, c):
    """Dehors, les normales du panneau sont exactement celles de la peau du ventre : porte fermee, les reflets passent de l'une a l'autre sans cassure."""
    AT.normales_ponderees(o); me = o.data; nl = len(me.loops); vi, co, n, mi, tt = np.empty(nl, np.int32), np.empty(3 * len(me.vertices)), np.empty(3 * nl, np.float32), np.empty(len(me.polygons), np.int32), np.empty(len(me.polygons), np.int32)
    me.loops.foreach_get("vertex_index", vi); me.vertices.foreach_get("co", co); me.corner_normals.foreach_get("vector", n); me.polygons.foreach_get("material_index", mi); me.polygons.foreach_get("loop_total", tt); co = co.reshape(-1, 3); n = n.reshape(-1, 3).astype(float)
    M = ouvre(c); H = (np.stack([co[:, 0], co[:, 2], -co[:, 1]], 1) / IN - M[:3, 3]) @ M[:3, :3]; noir = np.repeat(np.array([m.name == NOIR for m in me.materials])[mi], tt); N = {}
    for i in np.unique(vi[noir]):
        x, y, a = H[i]
        if abs(y - y_peau(x, a)) < .004: q = M[:3, :3] @ normale_peau(x, a); N[i] = (q[0], -q[2], q[1])
    for l in np.nonzero(noir)[0]:
        if vi[l] in N: n[l] = N[vi[l]]
    me.normals_split_custom_set(n.tolist()); me.update(); o["normales"] = "champ"; return o


def ruban(P, fin, u0):
    """Cordon ferme pose sur une surface : sections (bout, sommet, bout, dessous) ; u0 : place dans la texture."""
    Q, N, M = np.array(P).reshape(-1, 3), len(P), len(P[0]); F = [(M * i + k, M * i + (k + 1) % M, M * i + M + (k + 1) % M, M * i + M + k) for i in range(N - 1) for k in range(M)] + [tuple(range(M))[::-1], tuple(M * N - M + k for k in range(M))]
    s = np.cumsum([0] + [math.dist(P[i][1], P[i + 1][1]) for i in range(N - 1)]); y = [np.r_[0, np.cumsum([math.dist(p[k], p[(k + 1) % M]) for k in range(M)])] for p in P]
    UV = [[(u0 + s[i], y[i][k]), (u0 + s[i], y[i][k + 1]), (u0 + s[i + 1], y[i + 1][k + 1]), (u0 + s[i + 1], y[i + 1][k])] for i in range(N - 1) for k in range(M)] + [[(u0 + 60 + t + .1 * math.cos(2 * math.pi * k / M), .1 * math.sin(2 * math.pi * k / M)) for k in range(M)] for t in (0, 1)]
    vol = sum(np.dot(Q[f[0]], np.cross(Q[f[i]], Q[f[i + 1]])) for f in F for i in range(1, len(f) - 1)); return Piece().ajoute(Q, F if vol > 0 else [f[::-1] for f in F], UV if vol > 0 else [q[::-1] for q in UV], fin)


def milieux(L, k=99):
    """Ajoute entre deux lignes voisines d'un tableau (abscisse, valeurs) le point milieu d'une courbe cubique, sur les k premiers intervalles : contour arrondi au lieu d'une ligne brisee."""
    L = np.array(L, float); D = np.gradient(L, L[:, 0], axis=0); M = (L[1:] + L[:-1]) / 2 + (D[:-1] - D[1:]) * np.diff(L[:, 0])[:, None] / 8
    L = np.vstack([L, M[:k]]); return L[np.argsort(L[:, 0])]


def cordon(c):
    """Mastic creme etale a la main sur la levre de la porte gauche : un bourrelet au pied de la rampe basse, une trainee mince le long du bord libre ; les deux partent du coin avant, laissent entre eux une langue blanche et se rejoignent a 8 pouces de l'avant [P]. A droite la photo ne montre aucune teinte de mastic : rien."""
    e = lambda a: xch(-a); P = [[pt(c, e(a) - d + u, LEVRE + v, -a) for u, v in ((-.05, .001), (0, .017), (.06, .001), (0, -.03))] for a, d in milieux(((45.33, .44), (45.45, .66), (45.80, .90)))]          # devant la rampe, sur la levre nue
    A = [46.32, 46.65, 47.3, 48.2, 49.4, 51.0, 53.0, 55.4, 58.2, 61.6, 65.6, 70.5, 75.6, 80.2]; l = [.10, .17, .22, .24, .17, .21, .16, .19, .13, .15, .11, .12, .09, .03]
    R = [46.25, 46.92, 52.4, 56.5, 60.2, 62.6, 66.44, 71.8, 78.4, 80.7]; g = [(e(a) - q[4], (q[2] - LEVRE) / (q[5] - q[4])) for a in R for q in (profil_porte(c, -a),)]          # files de la porte : le bourrelet se pose sur ses facettes
    for a, w, m in milieux([(a, w, .012 * (-1) ** n * (w > .1)) for n, (a, w) in enumerate(zip(A, l))], 9):
        u0, r = (float(np.interp(a, R, [q[k] for q in g])) for k in (0, 1)); w1 = max(w * .45, .052); f = .025 * r * (.025 - m) / .06
        P += [[pt(c, u, v, -a) for u, v in ((u0 - w1, LEVRE + r * w1 + .003), (u0 + .01 + m, LEVRE + f + .006 + .03 * w), (u0 + max(w * .8, .072) + m, LEVRE + .002), (u0, LEVRE - .03))]]
    T = [(45.30, .47, .39), (45.52, .44, .22), (45.85, .37, .16), (46.4, .42, .19), (47.2, .38, .11), (48.1, .50, .17), (49.3, .45, .10), (50.3, .57, .15), (51.6, .60, .19), (52.8, .83, .12), (55.2, .80, .20), (58.0, .80, .31), (61.7, .60, .56)]          # trainee : (abscisse, bouts comptes depuis le bord libre)
    B = [[pt(c, e(a) - d, LEVRE + v, -a) for d, v in ((d1, .001), (d0 + .42 * (d1 - d0), h), (d0, .001), ((d0 + d1) / 2, -.03))] for a, d1, d0, h in milieux([(*q, .006 + .004 * (n % 2)) for n, q in enumerate(T)])]
    return lisse((ruban(P, "mastic_porte", 9000) + ruban(B, "mastic_porte", 9100)).T(ouvre(c)), 60)


# ------------------------------------------------------------------ quincaillerie
def vis(r=.125, h=.07, n=8, fin="cadmium_jaune", petite=False):
    """Vis a tete bombee avec son empreinte, base en z = 0. petite : tete de 4 mm, un seul pan bombe."""
    return revolution([(-.02, 0), (-.02, r)] + ([(h, r * .60)] if petite else [(h * .55, r * .88), (h, r * .50)]) + [(h * .30, 0)], n, fin, seuil=50)


def hexa(plat, h, z0=0.0, fin="visserie"):
    """Petit six pans plein, arete superieure chanfreinee."""
    return bloc([polaire(plat / math.sqrt(3), 60 * k) for k in range(6)], z0, z0 + h, c=.075 * plat, fin=fin)


def boulon(plat, h, fil=0.0, sort=0.0, fin="visserie", rond=0.0, fin_fil=None, n=6):
    """Tete ou ecrou six pans, base en z = 0 ; rond : rayon de la rondelle ; fil, sort : rayon et depassement du bout filete."""
    e = .035 if rond else 0.0; p = hexa(plat, h, e - .02, fin)
    if rond: p = p + revolution([(-.02, 0), (-.02, rond), (e, rond), (e, 0)], 12, fin)
    if fil: z = e + h - .02; p = p + revolution([(z - .03, 0), (z - .03, fil), (z + sort - .03, fil), (z + sort, fil - .03), (z + sort, 0)], n, fin_fil or fin)
    return p


def mastic(r, h=.09, n=8): return revolution([(-.02, 0), (-.02, r), (h * .55, r * .86), (h, r * .58), (h, 0)], n, "mastic_noir", seuil=60)


def partage(l, h):
    """Noeuds d'une charniere de longueur l, distances depuis son bout avant : ceux de la porte (deux demis aux bouts, deux entiers), ceux de la lame fixe (trois) [C]."""
    w = (l - 2 * h) / 5; t = [0, h, h + w, h + 2 * w, h + 3 * w, h + 4 * w, l - h, l]; q = [(t[i] + (.012 if i else 0), t[i + 1] - (.012 if i < 6 else 0)) for i in range(7)]; return q[::2], q[1::2]


H_NOEUD, R_NOEUD = (.32, .32, .32), (.17, .18, .18)                           # demi-noeuds des bouts et rayons, par charniere


def lames(c):
    """Lames de charniere solidaires de la porte : crochets noirs et lame claire a l'avant, lames encastrees au milieu et a l'arriere."""
    P = []; A = lambda p, a, ordre="UDV", at=(0, 0, 0): P.append(pose_peau(p, c, a, ordre, at, *((.18, .60) if a == A0 else (.17, .36))))
    # avant : la peau noire s'evase et enveloppe le noeud ; lame claire tangente au noeud, chant avant noir coupe en biais, trois boulons dores [P]
    r = R_NOEUD[0]; q = [(.76, .03), (.76, -.002), (.60, -.012), (.45, -.036), (.30, -.078), (.15, -.138)] + [(r * math.cos(math.radians(t)), r * math.sin(math.radians(t))) for t in range(270, 89, -20)] + [(.26, .165), (.26, .03)]
    for b0, b1 in partage(CH[0][0] - CH[0][1], H_NOEUD[0])[0]: A(peint(extrusion(q, -b1, -max(b0, .045), fin=LAQUE, fin_cote=NOIR), lambda x, y, z: y > .155 and x > .05, BLANC), A0, "UVD")
    A(extrusion([(.17, .045), (.10, .10), (.10, .178), (1.01, .178), (.83, .045)], -.058, -.022, fin=LAQUE), A0, "UVD")
    A(peint(bloc(adouci([(.20, -.062), (.94, -.062), (.96, -.30), (.96, -2.50), (.20, -2.50)], [0, 0, .1, .10, 0], 45), .10, .172, c=.018, fin=BLANC), lambda x, y, z: z < .105, NOIR), A0)
    for x in (.50, 1.38, 2.25): A(revolution([(-.02, 0), (-.02, .106), (.050, .106), (.073, .084), (.073, .052), (.015, 0)], 10, "cadmium_jaune"), A0, at=(.63, -x, .172))
    # trois lames ivoire minces en eventail, prises sous le chant de la lame blanche et couchees sur la levre : bord libre (z, u, v) releve sur la photo d'un 960 (3l95vt) d'apres les trois boulons dores [P] ; epaisseur et racine cachee estimees [E]
    for u0, v0, e, k, B in ((.945, .150, .018, .58, [(-.07, .99, .172), (-.36, 1.06, .190), (-.68, 1.13, .214), (-1.40, 1.135, .226), (-2.28, 1.12, .218), (-2.48, 1.04, .180)]),
                            (.90, .142, .015, .38, [(-.07, 1.00, .150), (-.36, 1.05, .160), (-.62, 1.12, .178), (-1.0, 1.21, .206), (-1.50, 1.28, .274), (-1.86, 1.23, .232), (-2.05, 1.08, .166)]),
                            (.90, .140, .013, .50, [(-.07, 1.01, .143), (-.36, 1.10, .146), (-.60, 1.21, .150), (-1.0, 1.36, .156), (-1.17, 1.42, .164)])):
        A(voile([[(u0, v0, z), (u0, v0 + e, z), (.5 * (u0 + u), v0 + k * (v - v0) + e, z), (u, v + .7 * e, z), (u, v, z), (.5 * (u0 + u), v0 + k * (v - v0), z)] for z, u, v in B], "blanc_creme"), A0, "UVD")
    # milieu et arriere : lame affleurante et peinte en noir dehors, plaque debordante dedans
    for k in (1, 2):
        a, l, r, p = CH[k][0], CH[k][0] - CH[k][1], R_NOEUD[k], .04 * (k == 2)          # p : derriere, la lame s'arrete avant la fente
        q = [(.36, .02), (.36, .14)] + cercle(0, 0, r, 10, math.degrees(math.asin(.14 / r)), 360 + math.degrees(math.asin(.02 / r)))
        for b0, b1 in partage(l, H_NOEUD[k])[0]: A(extrusion(q, -b1, -b0, fin=NOIR), a, "UVD")          # noeuds noirs tout autour : porte fermee, on les voit de dehors par les jours
        A(peint(extrusion([(.32, .005), (.79 - p, .005), (.955 - p, -.16), (.955 - p, .16 - l), (.79 - p, -l - .005), (.32, -l - .005)], .012, .15, fin=BLANC), lambda x, y, z: z < .14, NOIR), a)
        if k == 1: A(peint(bloc([(.21, .05), (.95, .05), (1.14, -.14), (1.14, .14 - l), (.95, -l - .05), (.21, -l - .05)], .128, .182, c=.018, fin=BLANC), lambda x, y, z: z < .17, SOMBRE), a)          # dos et chant sombres : entre les noeuds on les voit de dehors, porte fermee
        else:          # derriere, la plaque suit le bord de l'encoche ; dehors tout est noir
            A(peint(bloc([(.21, .03), (.757, .03), (.94, -.153), (.94, .153 - l), (.757, -l - .03), (.21, -l - .03)], .128, .182, c=.018, fin=BLANC), lambda x, y, z: z < .17, SOMBRE), a)
        for x in (.385, l / 2, l - .385):
            A(vis(.13, .05, 7, "acier_phosphate"), a, at=(.79, -x, .182))                                                                           # petites tetes sombres [V]
            A(revolution([(.03, 0), (.03, .158 - p / 3), (.0095, .154 - p / 3), (.0095, 0)], 9, NOIR), a, at=(.77 - p / 2, -x, 0))                                              # tetes fraisees, a fleur dehors [C]
    return somme(P)


def rogne(P, y0):
    """Partie d'un contour au-dessus de la droite y = y0."""
    R = []
    for (x, y), (x_, y_) in zip(P, list(P[1:]) + [P[0]]):
        if y >= y0: R.append((x, y))
        if (y - y0) * (y_ - y0) < 0: R.append((x + (y0 - y) / (y_ - y) * (x_ - x), y0))
    return R


def fixes(c):
    """Lames fixes boulonnees sur le bord du puits, leurs trois noeuds et les axes brillants qui depassent."""
    P = []; A = lambda p, a, ordre="DVU", at=(0, 0, 0): P.append(pose(p, c, a, ordre, at, False))
    for k, (a, a1) in enumerate(CH):
        l = a - a1; r = R_NOEUD[k]; ht = (1.25, 1.05 if c > 0 else .78, .95)[k]; vt = .42 if k == 2 else .27; e0, e1 = (.08, .15) if k == 2 else (-.04, .03)          # derriere, la platine est au ras des noeuds et de la lame ouverte [V]
        t0, t1 = math.degrees(math.acos((e0 + .005) / r)), 360 + math.degrees(math.acos((e1 - .008) / r)); n = [(e0 + .005, vt)] + cercle(0, 0, r, 9, t0, t1) + [(e1 - .008, vt)]
        for b0, b1 in partage(l, H_NOEUD[k])[1]: A(extrusion(n, -b1, -b0, fin=NOIR), a, "UVD")
        if k == 0: q = [(-.34, .205), (-.34, ht - .15), (-.49, ht)] + ([(-3.55, ht), (-3.02, .62), (-2.18, .60), (-2.18, .205)] if c > 0 else [(-1.86, ht), (-1.97, ht - .15), (-1.97, .205)])          # bord arriere en grand biais a gauche, droit a droite [P]
        elif k == 1: q = [(0, .205), (0, ht - .18), (-.18, ht), (.18 - l, ht), (-l, ht - .18), (-l, .205)]
        else: q = adouci([(-.22, .245), (-.22, ht), (-l - .60, ht), (-l - .60, .245)], [.35] * 4)          # decalee vers l'arriere de la lame [V] ; la porte fermee passe a 0,04 dessous
        A(peint(bloc(q, e0, e1, c=.018, fin="interieur_noir" if k == 1 else BLANC), lambda x, y, z: y < .24, SOMBRE), a); A(extrusion(rogne(rentre(q, -.045), .235 if k == 2 else .195), -.135, e0 + .01, fin="mastic_noir"), a)
        if k == 0: A(bloc([(-1.90, .205), (-1.90, .36), (-2.95, .36), (-2.95, .205)], -.06, -.012, c=.012, fin=BLANC), a)
        for x in ((-.52, -1.20) if c > 0 else (-.62, -1.60), (-.42, .42 - l), (-.64, -l - .05))[k]:
            if k == 2: A(mastic(.27, .10, 10) + boulon(.36, .17, .10, .08, "acier_phosphate"), a, at=(x, .565, e1))
            else: A(vis(.16, .075, 8, "cadmium_jaune" if k == 0 else "acier_phosphate"), a, at=(x, .45 if k == 0 else .62 if ht > .9 else .50, .03))
        z0, z1, r = (-.012, -l - .02, .108) if k == 0 else (.13, -l - .16, .12); A(revolution([(z1, 0), (z1, r - .035), (z1 + .035, r), (z0 - .02, r), (z0, r - .02), (z0, 0)], 12 if k == 0 else 10, "acier_nu" if k == 0 else SOMBRE), a, "UVD")          # axes sombres au milieu et derriere : leurs bouts se voient de dehors dans les crans de la peau
    return somme(P) + goujon(c)


# ------------------------------------------------------------------ lattes vissees et joints
LATTES = [(-47.47, CH[1][0] + .15), (CH[1][1] - .12, -73.60), (-73.70, CH[2][0] + .15), (CH[2][1] - .12, A_BOUT + .80)]                # la latte est coupee devant chaque charniere, et une fois au milieu de son troncon arriere [V] ; le dernier troncon suit la rallonge demandee
VIS_LATTE = [np.linspace(-47.93, LATTES[0][1] + .30, 15), np.linspace(LATTES[1][0] - .36, -73.25, 6), np.linspace(-74.05, LATTES[2][1] + .30, 6), np.linspace(LATTES[3][0] - .36, LATTES[3][1] + .30, 7)]          # quinze vis au pas de 1,06 devant (mesure 1,02 a 1,07 sur le 960 et 1,05 sur un 900), deux fois six derriere [P] [V]


def latte(c):
    """Lattes en L vissees sur le bord interieur : ame plate contre la porte, aile debout cote charniere, coins ronds."""
    P = []; S_ = lambda um, vm, a, d=0.0: [(x, y, a - d * q) for x, y, q in ((.285, .190, 1), (um, .190, 1), (um, .220, 1), (um - .015, .235, 1), (.42, .235, 1), (.345, .260, .7), (.314, .32, 0), (.262 + (.505 - vm) * .35, vm - .014, 0), (.248 + (.505 - vm) * .35, vm, 0), (.222 + (.505 - vm) * .35, vm, 0), (.208 + (.505 - vm) * .35, vm - .014, 0), (.256, .29, 0), (.262, .22, .5))]          # aile penchee sur le joint, conge entre les deux ailes ; d : recul de l'ame au bout [P]
    for i, (a0, a1) in enumerate(LATTES):
        av = [(.90, .505, 0, 0)] if i == 2 else [(.74, .488, 0, .08), (.85, .500, .04, .17), (.90, .505, .16, .32)]; ar = [(.90, .505, .25), (.84, .498, .06), (.70, .48, 0)]; n = max(1, math.ceil((a0 - a1) / 5.0))          # grand arrondi au coin bas de l'avant [P]
        P.append(couche(noircit(voile([S_(u, v, a0 - e, d) for u, v, e, d in av] + [S_(.90, .505, a0 + (a1 - a0) * t / n) for t in range(1, n)] + [S_(u, v, a1 + e) for u, v, e in ar], BLANC), 9), c))
        for a in VIS_LATTE[i]: P.append(pose_peau(vis(.082, .052, 7, BRUNI, True), c, float(a), at=(.50, 0, .235)))          # petites, brunes et ternes, pas dorees comme celles de la lame avant [P]
    return somme(P)


def joint(c):
    """Joint tubulaire rouge, d'un seul tenant de la charniere avant au bout arriere : pince sous la latte, il se resserre et passe par-dessus les noeuds des charnieres, puis tourne avec le coin rond de la porte ; ouvert a l'avant. Le dessous, qu'on verrait de dehors par la fente porte fermee, est noirci."""
    P = []; ang = (62, 95, 130, 165, 200, 235, 268, 300, 330, 0, 30); R_ = lambda r, z, u=.115, v=.385: [(u + r * math.cos(math.radians(t)), v + r * math.sin(math.radians(t)), z) for t in ang]; D_ = lambda z: R_(.155, z)[:7] + [(.215, .245, z), (.252, .282, z), (.232, .40, z), (.212, .519, z)]          # D : rond cote charniere, base plate contre l'aile de la latte [P]
    a0, ac, uc = -47.33, A_BOUT + R_COIN, .03 + R_COIN; q = [R_(.112, a0 - .6), R_(.112, a0), D_(a0)]; suite = lambda b: [D_(q[-1][0][2] + (b - q[-1][0][2]) * t / n) for n in (max(1, math.ceil((q[-1][0][2] - b) / 5.0)),) for t in range(1, n + 1)]
    for k in (1, 2): q += suite(CH[k][0] + .34); q += [R_(.120, a, .240, max(.400, .335 - ecart(a))) for a in (CH[k][0] + .02, CH[k][1] - .02)] + [D_(CH[k][1] - .34)]
    q += suite(ac); q += [[(uc - (uc - u) * math.cos(t), v, ac - (uc - u) * math.sin(t)) for u, v, _ in D_(0)] for t in np.radians((15, 30, 45, 60, 74))]          # le joint tourne avec le coin de la porte
    q = voile(q, ROUGE, dec=0.0); peint(q, lambda x, y, z: a0 - .61 < z < a0 - .05 and math.hypot(x - .115, y - .385) < .122, "caoutchouc_noir"); P.append(couche(noircit(q), c))
    for k in (1, 2):          # languettes de caoutchouc aux deux bouts des encoches de charniere : porte fermee, on voyait par la les pieces blanches du fond du puits [E]
        for za, zb in ((CH[k][0] + .26, CH[k][0] - .03), (CH[k][1] + .03, CH[k][1] - .26)): u0 = .13 if k == 1 else .03; P.append(couche(voile([[(u0, .192, z), (.28, .192, z), (.28, .22, z), (u0, .22, z)] for z in (za, zb)], SOMBRE, dec=600), c))
    for i, (a0, a1) in enumerate(((-47.56, LATTES[0][1]),) + tuple(LATTES[1:])):
        z0, z1 = a0 + (0, -.06, .04, 0)[i], a1 + (.06, -.04, .06, .10)[i]; n = max(2, math.ceil((z0 - z1) / 5.0)); S_ = lambda um, z: [(0.03, .12, z), (um, .12, z), (um, .184, z), (.24, .184, z), (.10, .27, z)]
        P.append(couche(noircit(voile([S_(.80, z0), S_(.86, z0 - .05), S_(.875, z0 - .16)] + [S_(.875, z0 + (z1 - z0) * t / n) for t in range(1, n)] + [S_(.875, z1 + .24), S_(.82, z1 + .08), S_(.68, z1)], ROUGE, dec=300)), c))          # la semelle depasse des lattes devant et a leur coupure [P] [V]
    return somme(P)


def noircit(p, v=.45):
    """Porte fermee, tout ce qui regarde vers le bas ou vers la fente de charniere, sous la hauteur v, prend le noir mat du fond de joint : de dehors la ligne reste sombre."""
    for i, f in enumerate(p.f):
        q = p.v[list(f)]; n = np.cross(q[1] - q[0], q[2] - q[0]); n = n / max(np.linalg.norm(n), 1e-12); g = q.mean(0)
        if g[1] < v and (n[1] < (.15 if p.m[i] == ROUGE else -.30) or n[0] < -.55 or abs(n[2]) > .60) and p.m[i] in (ROUGE, BLANC): p.m[i] = SOMBRE
    return p


def poutre(c):
    """Rebord fixe pose sur le bord replie du puits, derriere les lames fixes : noir mat (la photo du 960 n'y montre rien de clair), jusqu'a la cloison ; derriere elle, rien : sur la photo officielle la paroi du puits descend d'un seul tenant jusqu'au mastic [P] ; plus bas la ou passent les leviers et la bielle de direction [E]."""
    P = []; N = "interieur_noir"
    for a0, a1, h, fin in ((-45.35, -47.10, 1.12, N), (-47.12, -62.55, .72 if c > 0 else .64, N), (-62.57, -66.85, 1.06 if c > 0 else .80, N), (-66.87, -70.95, .74, N), (-70.97, -74.95, 1.12, N)):
        z0, z1 = le_long(c, a0), le_long(c, a1); n = max(1, math.ceil((z0 - z1) / 9.5)); P.append(pose(voile([[(x, y, z0 + (z1 - z0) * t / n) for x, y in ((-.25, .32), (-.13, .32), (-.13, h - .02), (-.15, h), (-.25, h))] for t in range(n + 1)], fin), c, A0, "UVD", ouverte=False))
    return somme(P)


def goujon(c):
    """Goujon qui pend a une patte de la lame fixe avant, juste devant le bout du joint : tete six pans doree a droite, brunie a gauche [P]."""
    A = lambda p, at=(0, 0, 0): pose(p, c, A0, "UDV", at, False); g = c > 0; T = (.09 if g else .12, -2.0, 0); f = (BRUNI, "acier_phosphate") if g else ("cadmium_jaune", BRUNI); r = .052 if g else .088          # plus fin a gauche
    return A(bloc([(.01, -1.72), (.01, -1.94), (.06, -2.11), (.15, -2.13), (.205, -2.06), (.205, -1.90)], 1.0, 1.05, c=.015, fin=BLANC)) + A(hexa(1.93 * r, .23, 0, f[0]).T(rot("X", 180)), (*T[:2], .56)) + A(revolution([(.55, 0), (.55, r), (.77, r), (.77, .57 * r), (1.06, .57 * r), (1.06, 0)], 9, f[1]), T)


def equerre():
    """Equerre blanche du coin avant droit : plaque en travers, fendue depuis son bord exterieur, la fente cernee de jaune ; retour le long de l'avion avec son gros boulon dore [P]. Rien de semblable a gauche sur la photo."""
    P = []; A = lambda p, ordre="UVD", at=(0, 0, 0): P.append(pose(p, -1, A0, ordre, at, False)); f = lambda e, u: [(u, 1.547 + e), (.2785 + .37 * e, 1.3264 + .93 * e)] + [(.26 + (.05 + e) * math.cos(math.radians(t)), 1.28 + (.05 + e) * math.sin(math.radians(t))) for t in (32, -22, -76)] + [(.2415 - .37 * e, 1.2336 - .93 * e), (u, 1.363 - e)]          # fente ouverte
    A(bloc([(-.17, 1.10), (-.12, .93), (.03, .67), (.24, .595), (.34, .42), (.455, .42), (.455, 1.80), (.36, 1.90), (-.17, 1.90)] + f(0, -.17), -3.44, -3.36, c=.018, fin=BLANC)); A(bloc([(-.165, 1.31), (.22, 1.165), (.43, 1.14), (.43, 1.86), (-.165, 1.86)] + f(.004, -.165), -3.37, -3.337, c=.008, fin="cadmium_jaune"))
    A(bloc([(-3.385, .42), (-3.90, .42), (-4.06, .58), (-4.06, 1.32), (-3.90, 1.54), (-3.385, 1.84)], .39, .455, c=.02, fin=BLANC), "DVU"); A(boulon(.33, .17, .085, .16, "cadmium_jaune", .195, "visserie"), "DVU", (-3.74, .75, .455))
    return somme(P)


# ------------------------------------------------------------------ ferrure de porte et bielles
def ferrure(c):
    """Base en U a quatre boulons noyes dans le mastic, deux bossages carres, axe acier avec tete, rondelle, ecrou et goupille [C]."""
    q = K.accroche(c); M = cadre(c, q[2], "DUV"); U, V = K.BIELLE_PORTE[c]["u"], K.BIELLE_PORTE[c]["v"]; s = np.linalg.solve(M, np.r_[q, 1.0])[:3] - (0, U, V); P = []; A = lambda p, T=np.eye(4): P.append(p.T(T)); z = profil_porte(c, q[2])[3] + .04           # axe de la chape en (0 ; U ; V) ; z : dessus de la base, posee sur le plateau
    A(bloc(adouci([(-1.02, U - .90), (-.345, U - .90), (-.345, U + .23), (.345, U + .23), (.345, U - .90), (1.02, U - .90), (1.02, U + .85), (-1.02, U + .85)], [.33, .33, 0, 0, .33, .33, .28, .28], 30), z - .12, z, c=.02, fin=BLANC))
    YZ = np.array([[0, 0, 1, 0], [1, 0, 0, U], [0, 1, 0, 0], [0, 0, 0, 1.0]]); pied = [(-.33, z - .015), (-.24, z + .05), (-.20, z + .19), (-.20, V + .17), (.20, V + .17), (.20, z + .19), (.24, z + .05), (.33, z - .015)]          # bossages sur leur pied evase
    for x0, x1, h, b in ((.395, .97, .03, .045), (-.97, -.395, .045, .03)): A(bloc(pied, x0, x1, c=h, bas=b, fin=BLANC), YZ)
    for x in (.68, -.68):
        for y in (U - .56, U + .52): A(mastic(.25, .05) + hexa(.36, .14, 0, "acier_phosphate") + revolution([(.11, 0), (.11, .10), (.17, .10), (.17, 0)], 6, "acier_phosphate"), tra(x, y, z))
    X = repere((0, U, V), (1, 0, 0), (0, 0, 1)); A(revolution([(-1.03, 0), (-1.03, .13), (-1.01, .17), (-.955, .17), (-.955, .135), (.99, .135), (.99, .10), (1.33, .10), (1.33, 0)], 12, "acier_nu") + revolution([(.95, 0), (.95, .215), (1.03, .215), (1.03, 0)], 12, "visserie") + hexa(.34, .16, 1.02, "acier_nu"), X)
    A(goupille((1.23, U - .22, V), (0, 1, 0), .44, "acier_nu"))
    return somme(P).T(ouvre(c) @ M @ tra(*s))


def bielle(c):
    """Bielle de porte : languette articulee sur l'axe de la ferrure, rotule boulonnee, tige filetee et contre-ecrou, tube clair, bague, puis chape d'acier bruni autour du levier."""
    p0, p1 = K._pt(ouvre(c), K.accroche(c)), np.array(K.bout_manivelle(c, 0)); l = float(np.linalg.norm(p1 - p0)); z = (p1 - p0) / l; d = axe(c, A0)[1]; x = norme(d - (d @ z) * z); y = np.cross(z, x); y = y if y[0] * c > 0 else -y
    M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = x, y, z, p0; P = []; A = lambda p, T=np.eye(4): P.append(p.T(M @ T))                     # x : axe de la ferrure ; y : dehors ; z : vers le levier
    A(bloc([(.13, -.20), (.22, -.11), (.22, .11), (.13, .20), (-.13, .20), (-.22, .11), (-.22, -.11), (-.13, -.20)], -.26, .26, c=.05, fin=BLANC, bas=.05), np.array([[0, 0, 1, 0], [0, 1, 0, 0], [1, 0, 0, 0], [0, 0, 0, 1.0]]))
    A(bloc([(-.30, .14), (.30, .14), (.30, .90), (.18, 1.04), (-.18, 1.04), (-.30, .90)], .10, .28, c=.02, fin=BLANC), np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, 1, 0, 0], [0, 0, 0, 1.0]]))
    Y = repere((0, 0, .72), (0, 1, 0), (0, 0, 1)); A(revolution([(-.10, 0), (-.10, .25), (-.08, .27), (.101, .27), (.101, 0)], 16, "acier_sombre") + revolution([(-.145, 0), (-.145, .15), (-.09, .185), (.09, .185), (.09, 0)], 12, BRUNI) + tige(.26, .42, .10, 8, "visserie") + hexa(.36, .16, .14).T(rot("X", 180)) + hexa(.36, .15, .265), Y)
    zt = l - 2.25; A(revolution([(.90, 0), (.90, .105), (1.80, .105), (1.80, 0)], 10, "acier_phosphate") + hexa(.36, .17, 1.58))
    A(revolution([(1.76, 0), (1.76, .125), (1.94, .18), (zt - .10, .18), (zt + .02, .15), (zt + .02, 0)], 16, "soute_blanc") + revolution([(zt, 0), (zt, .215), (zt + .11, .215), (zt + .11, 0)], 16, "visserie") + hexa(.40, .15, zt + .10, "acier_phosphate") + revolution([(zt + .20, 0), (zt + .20, .155), (l - 1.16, .155), (l - 1.0, .21), (l - .74, .21), (l - .74, 0)], 14, BRUNI))
    w = norme(np.array([1.0, 0, 0]) - z[0] * z); C = np.eye(4); C[:3, 0], C[:3, 1], C[:3, 2], C[:3, 3] = np.cross(w, z), z, w, p1; B = lambda p: P.append(p.T(C)); q = [(-.20, -.66), (.20, -.66)] + cercle(0, 0, .23, 7, -10, 190)      # chape : axe parallele au levier
    B(bloc(q, .205, .305, c=.02, fin=BRUNI)); B(bloc(q, .205, .305, c=.02, fin=BRUNI).T(np.diag([1, 1, -1, 1.0])))
    B(boite((-.19, .19), (-.78, -.52), (-.300, .300), fin=BRUNI, chanfrein=.04)); B(tige(-.29, .29, .12, 8, "acier_nu")); B(boulon(.34, .15, .10, .10, "visserie").T(tra(0, 0, .305))); B(boulon(.34, .16, 0, 0, "visserie").T(tra(0, 0, -.305) @ rot("X", 180)))
    return somme(P)


# ------------------------------------------------------------------ arbre, leviers, came
I4 = np.eye(4); X_LEV, X_CAM = K.MANIVELLE_X[-1], K.MANIVELLE_X[1]; RL = K.MANIVELLE_R
OEIL = {c: (-RL * math.cos(math.radians(q)), RL * math.sin(math.radians(q))) for c, q in K._REPOS.items()}          # axe du bout des leviers, trappes ouvertes


def arbre():
    """Tube blanc de l'arbre et ses deux embouts tournant dans les rotules des attaches."""
    x = K.ARBRE_X[1]; p = revolution([(.42 - x, 0), (.42 - x, K.R_ARBRE - .02), (.44 - x, K.R_ARBRE), (x - .44, K.R_ARBRE), (x - .42, K.R_ARBRE - .02), (x - .42, 0)], 32, "train_blanc")
    for s in (1, -1): p = p + revolution([(x - .43, 0), (x - .43, .29), (x + .18, .29), (x + .20, .27), (x + .20, 0)], 16, "acier_poli").T(np.diag([1, 1, s, 1.0]))          # tourillons, caches dans les paliers
    return p.T(M_ARBRE)


def bouts():
    """Bagues d'extremite, contre les paliers. Les petits leviers a fourche et leur douille d'acier bruni de l'arbre T700 (TBM 700) sont absents : ni la photo de face du 960 (28kemb) ni la video d'un 900 (kg2lec) n'en montrent devant la gaine rouge."""
    p = Piece(); x = K.ARBRE_X[1] - .46
    for s in (1, -1): p = p + revolution([(x - .50, .39), (x - .50, .47), (x - .47, .50), (x - .03, .50), (x, .47), (x, .39)], 28, "train_blanc", ferme=True).T(np.diag([1, 1, s, 1.0]))
    return p.T(M_ARBRE)


def traversant(x, ang, r, tete="train_blanc", ecrou_="train_blanc"):
    """Boulon qui traverse le manchon et l'arbre : tete six pans du cote 'ang' (degres depuis le haut, vers l'avant), ecrou et bout filete en face."""
    d = np.array([math.cos(math.radians(ang)), math.sin(math.radians(ang)), 0]); o = np.array([0, 0, x]); return boulon(.34, .15, fin=tete).T(repere(o + d * (r - .012), d, (0, 0, 1))) + boulon(.34, .19, .085, .13, ecrou_, 0, "visserie").T(repere(o - d * (r - .012), -d, (0, 0, 1)))


def boulons():
    """Boulonnerie de l'arbre : boulons des bagues d'extremite, du levier et de la came."""
    P = []
    for s in (1, -1): P.append(traversant(s * (K.ARBRE_X[1] - .71), 85, .50))
    P += [traversant(X_LEV + .50, 0, .50, "train_blanc", "visserie"), traversant(X_LEV + .18, 90, .50), traversant(1.86, 0, .50), traversant(2.24, 280, .50, "train_blanc", "cadmium_jaune")]          # un ecrou dans le creux du levier, un ecrou dore dans la poche de la came [C]
    return somme(P).T(M_ARBRE)


def paroi(ext, inte, libre, socle, fond=None, b=.05, fin=BLANC):
    """Paroi venue de matiere avec une plaque : files de points exterieurs et interieurs (dy, da), abscisse du bord libre a chaque file ; socle : abscisse de la face interieure de la plaque ; fond : dos de la paroi quand elle borde la plaque (sinon elle est posee dessus, avec un conge de chaque cote)."""
    s = 1 if libre[0] > socle else -1; S_ = []
    for o, i, x in zip(np.array(ext, float), np.array(inte, float), libre):
        e = np.linalg.norm(i - o); w = (i - o) / e; h = abs(x - socle); c, g = min(.02, .3 * h), min(b, .45 * h); q = [(o, x - s * c), (o + w * c, x), (i - w * c, x), (i, x - s * c), (i, socle + s * g), (i + w * g, socle - s * .015)]
        q += [(o - w * g, socle - s * .015), (o, socle + s * g)] if fond is None else [(o + w * .6 * e, fond), (o + w * .02, fond), (o, fond + s * .02)]; S_.append([(*p, z) for p, z in q])
    return voile(S_, fin)


def levier():
    """Levier droit : boitier triangulaire, creux ouvert vers la gauche ou l'on voit l'ecrou du manchon, oeil au bout."""
    x0, x1, xw = X_LEV - .06, X_LEV + .70, X_LEV + .06; sn = (.47 - .31) / RL; cs = math.sqrt(1 - sn * sn); e = .09; t = (-.10, -.50, -1.4, -2.4, -3.25, -RL - .014)
    ext = [(p, (.47 + sn * p) / cs) for p in t]; inte = [(p + sn * e, q - cs * e) for p, q in ext]; a0 = math.degrees(math.acos(-sn)); A = np.linspace(a0, 360 - a0, 9)[1:-1]
    ext += [(-RL + .31 * math.cos(math.radians(a)), .31 * math.sin(math.radians(a))) for a in A]; inte += [(-RL + .22 * math.cos(math.radians(a)), .22 * math.sin(math.radians(a))) for a in A]; ext += [(p, -q) for p, q in ext[5::-1]]; inte += [(p, -q) for p, q in inte[5::-1]]
    libre = [float(np.interp(-p, [.50, 3.25], [x1, xw + .035])) for p, q in ext]
    f = bloc(enveloppe([(0, 0, .44), (-RL, 0, .28)], 14), x0, xw, c=.02, bas=.02, trous=[cercle(-RL, 0, .125, 9)], fin="train_blanc") + paroi(ext, inte, libre, xw, x0 + .012, .06, "train_blanc")
    return lisse((f + revolution([(x0, 0), (x0, .475), (x0 + .025, .50), (x1 - .025, .50), (x1, .475), (x1, 0)], 28, "train_blanc")).T(M_ARBRE @ rot("Z", -K._REPOS[-1])), 40)


def piste():
    """Limites avant et arriere balayees par le galet dans le repere de l'arbre au repos : fonctions da(dy)."""
    r = .445; o = np.array(K.ARBRE[1:]); T = K.profil_came(120) - o; E = np.array([K.galet(f)[1:] - o for f in np.linspace(66, K.ENGAGE, 90)]); y = np.linspace(-.82, -5.4, 60)

    def bord(Q, s):
        out = []
        for t in y: d = np.abs(Q[:, 0] - t); k = d < r; out.append((Q[k, 1] + s * np.sqrt(r * r - d[k] ** 2)) @ [1] if k.sum() == 1 else (max if s > 0 else min)(Q[k, 1] + s * np.sqrt(r * r - d[k] ** 2)) if k.any() else np.nan)
        out = np.array(out); g = np.isfinite(out); return np.interp(-y, -y[g], out[g])
    return y, bord(np.vstack([T, E]), 1), bord(np.vstack([T, E]), -1)


def came():
    """Bras de came : canal en U ouvert en bas ou entre le galet de la jambe ; sa joue avant suit le lieu du galet, le galet la pousse et ferme les portes. Plaque pleine a gauche, joues echancrees a droite, poche avec son ecrou dore [C]."""
    y, av, ar = piste(); x1, xm = X_CAM + .05, X_CAM - .06; lim = lambda Q, p, b: float(np.interp(-min(max(p, b), -1.35), -y, Q)); e1, e2, e3 = .13, .11, .12
    fa = lambda p: lim(av, p, -4.55) + .004; ea = lambda p: e1 - .05 * min(max((-4.5 - p) / .35, 0.0), 1.0); fr = lambda p: lim(ar, p, -4.45) - .05                                 # faces interieures des joues avant et arriere
    D = fa(0) + e1; c = np.array([-.60, D - .03]); L = float(np.linalg.norm(c)); u = c / L; b = math.asin(.47 / L); n = np.array([u[1], -u[0]]) * math.cos(b) + u * math.sin(b); h = lambda da, e: (float(((.5 - e) - n[1] * da) / n[0]), da)      # aile superieure tangente au manchon
    # aile superieure echancree, coin, puis joue avant : une seule bande qui borde la plaque
    q = [.12, .93, .97, 1.06, 1.22, 1.42, 1.62, 1.78, 1.87, 1.91, 2.7]; ext, inte = [h(d, 0) for d in q], [h(d, e3) for d in q]; libre = [1.60, 1.60] + [1.44 + math.sqrt(.46 ** 2 - (d - 1.42) ** 2) for d in q[2:9]] + [1.48, 1.50]
    ext += [h(D - .09, 0), (h(D, 0)[0] - .09, D)]; inte += [h(D - e1 - .03, e3), (h(D - e1, e3)[0] - .03, D - e1)]; libre += [1.61, 1.62]          # le bras du galet passe a x 1,56
    q = [-1.1, -1.6, -2.1, -2.48, -2.58, -2.70, -2.82, -2.94, -3.25, -3.6, -3.95, -4.25, -4.55, -4.74, -4.92]; ext += [(p, fa(p) + ea(p)) for p in q]; inte += [(p, fa(p)) for p in q]; libre += list(np.interp([-p for p in q], [2.48, 2.58, 2.70, 2.82, 2.94, 4.74, 4.92], [1.62, 1.625, 1.67, 1.75, 1.78, 1.78, 2.13]))
    f = paroi(ext, inte, libre, xm, x1 - .012, .07, "acier_phosphate")
    q = [h(fr(0), e3 - .04)[0], -1.0, -1.93, -1.99, -2.07, -2.18, -3.0, -3.7, -4.2, -4.45]; f = f + paroi([(p, fr(p) - e2) for p in q], [(p, fr(p)) for p in q], [1.50, 1.50, 1.50, 1.60, 1.76, 1.81, 1.81, 1.81, 1.81, 2.06], xm, None, .07, "acier_phosphate")
    a, z = np.array([-.36, .24]), np.array([-3.36, fr(-3.36) - e2 / 2]); w = norme(np.array([z[1] - a[1], a[0] - z[0], 0]))[:2] * .05; f = f + paroi([a + w, z + w], [a - w, z - w], [2.05, 2.05], xm, None, .06, "acier_phosphate")               # nervure entre le manchon et la joue arriere
    bord = [h(.10, .03), h(D - .10, .03), (h(D, 0)[0] - .10, D - .03)] + [(p, fa(p) + ea(p) - .03) for p in (-1.6, -2.1, -2.5, -2.9, -3.25, -3.6, -3.95, -4.25, -4.55, -4.90)] + [(-4.84, 3.0)] + cercle(-RL, 0, .37, 6, 201, 268) + cercle(0, 0, .5, 9, 268, 360 + math.degrees(math.atan2(n[1], n[0])) - 4)
    f = f + bloc(bord, xm, x1, c=.02, bas=.02, trous=[cercle(*OEIL[1], .125, 9)], fin="acier_phosphate") + revolution([(1.62, 0), (1.62, .475), (1.645, .50), (xm + .03, .50), (xm + .03, 0)], 28, "train_blanc")
    return lisse(f.T(M_ARBRE), 40)


def patin():
    """Petit tampon sombre au bas arriere de la porte droite, contre l'arete basse du plateau : cadre de caoutchouc et fond gris sombre en retrait ; place et taille mesurees sur la photo du 900 [V]."""
    c = -1; f = lambda u, a, z: pt(c, u, profil_porte(c, a)[2] - .02 + z, a); q = [(5.02, -85.28), (5.03, -85.62), (5.10, -85.95), (5.24, -86.22), (5.46, -86.32), (5.52, -86.05), (5.49, -85.28)]
    p = bloc(q, 0, .085, c=.018, trous=[rentre(q, .075)], fin="caoutchouc_noir") + bloc(rentre(q, .05), 0, .05, c=0, fin="acier_phosphate"); p.v = np.array([f(u, a, z) for u, a, z in p.v]); return p.T(ouvre(c))


# ------------------------------------------------------------------ liste des pieces et decor
def pieces():
    R = []

    def met(p, nom, os_, libelle, ref, eclate, niv, densite=1.0): p = p if hasattr(p, "data") or hasattr(p, "angle") else lisse(p, 40); R.append(dict(p=p, nom="TRAPPE_" + nom, os_=os_, atlas="S", densite=densite, eclate=eclate, niv=niv, ref=ref, libelle=libelle))
    for c, n in COTES:
        cote = "gauche" if c > 0 else "droite"
        met(panneau(c, "TRAPPE_PORTE_" + n), "PORTE_" + n, "PORTE_" + n, "Trappe %s : panneau composite, peau noire dehors, plateau blanc dedans, droit jusqu'à 3 mm de la cloison arrière" % cote, "[P] [V]", (7 * c, -5, 0), 5)
        if c > 0: met(cordon(c), "MASTIC_" + n, "PORTE_" + n, "Mastic crème étalé au pied de la rampe et sur la lèvre de la trappe %s" % cote, "[P]", (6 * c, -4, 0), 5)
        met(lames(c), "LAMES_" + n, "PORTE_" + n, "Lames de charnière de la trappe %s : crochets noirs à l'avant, lames boulonnées au milieu et à l'arrière" % cote, "[P] [C]", (5 * c, -1, 0), 4)
        met(latte(c), "LATTE_" + n, "PORTE_" + n, "Lattes vissées de la trappe %s, elles pincent le joint" % cote, "[P] [V]", (3 * c, -2, 0), 4)
        met(joint(c), "JOINT_" + n, "PORTE_" + n, "Joint tubulaire rouge de la trappe %s" % cote, "[P] [V]", (4 * c, -1.5, 0), 4, .7)
        met(ferrure(c), "FERRURE_" + n, "PORTE_" + n, "Ferrure de la trappe %s, où s'attache sa bielle : base en U, deux bossages et axe d'acier" % cote, "[C] [V]", (2 * c, -3, 0), 3)
        met(bielle(c), "BIELLE_" + n, "BIELLE_PORTE_" + n, "Bielle de la trappe %s, de l'arbre de commande à la porte" % cote, "[V] [C]", (2 * c, 0, 3), 2)
        met(fixes(c), "CHARNIERES_" + n, "FIXE", "Trois charnières %s : lames fixes, nœuds et axes" % ("gauches" if c > 0 else "droites"), "[C] [V]", (4 * c, 2, 0), 3)
        met(poutre(c), "POUTRE_" + n, "FIXE", "Cornière fixe du bord %s du puits" % cote.replace("droite", "droit"), "[E]", (6 * c, 3, 0), 1, .7)
    met(equerre(), "EQUERRE_D", "FIXE", "Équerre avant droite, avec sa fente cernée de jaune et son boulon doré", "[P]", (-3, 3, 3), 2)
    met(patin(), "PATIN", "PORTE_D", "Tampon de caoutchouc de la trappe droite", "[V]", (-5, -4, -2), 4)
    met(arbre(), "ARBRE", "ARBRE_PORTES", "Arbre de commande des trappes et ses embouts", "[C] [V]", (0, 3, 0), 1)
    met(bouts(), "BOUTS", "ARBRE_PORTES", "Bagues d'extrémité de l'arbre, contre ses paliers", "[E]", (0, 5, 0), 1)
    met(boulons(), "BOULONS", "ARBRE_PORTES", "Boulons de l'arbre : bagues, levier et came", "[C]", (0, 6, 0), 1)
    met(levier(), "LEVIER_D", "ARBRE_PORTES", "Levier triangulaire de la trappe droite", "[C] [V]", (-3, 4, 0), 2)
    met(came(), "CAME", "ARBRE_PORTES", "Bras de came : le galet de la jambe le pousse et ferme les trappes", "[C] [P]", (4, 4, 0), 2)
    return R


def _decor():
    a, u = -48.50, 3.07; O = ouvre(-1); p = (K.y_ventre(a + .5) - K.y_ventre(a - .5)); o = K._pt(O, pt(-1, u, profil_porte(-1, a)[2], a)); n, x = O[:3, :3] @ norme(np.array([0, 1.0, -p])), O[:3, :3] @ norme(np.array([0, -p, -1.0]))
    return dict(nom="placard_remorquage", sur="TRAPPE_PORTE_D", o=tuple(float(q) for q in o), n=tuple(float(q) for q in n), x=tuple(float(q) for q in x), l=2.75, h=2.05, forme="rect", libelle="Consigne de remorquage : ne pas braquer la roue de plus de 28 degrés", ref="[O] [P]")


DECORS = [_decor()]
