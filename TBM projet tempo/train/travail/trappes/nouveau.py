# -*- coding: utf-8 -*-
"""Trappes du train avant du TBM 960 et leur commande (module trappes, atlas S).

Reperes de travail :
  porte FERMEE, (u, v, a) : u = distance a la ligne de charniere vers le milieu, v = hauteur au-dessus de la peau exterieure (vers l'interieur du puits), a = axe de l'avion ;
     pt(c, u, v, a) donne le point H, c = +1 trappe gauche, -1 trappe droite ; tout ce qui appartient a une porte est ensuite ouvert par K.m_porte(c, K.ouverture(c)) ;
  cadre(c, a, ordre) : repere rectiligne pose sur l'axe de charniere, pour la quincaillerie ;
  arbre : (dy, da, x), origine sur K.ARBRE, trappes ouvertes.
Formes relevees sur : 3l95vt et ses agrandissements 07_qvp61u, 09_70ynwe, 10_abylut (TBM 960 de 2024, avant des portes : crochet, vis dorees, nez a alveoles, latte en L et joint rouge) [P] ;
  z1ljcq, kg2lec, kccrtt, kf8zad (interieur d'un TBM 900 : lattes vissees, charnieres, ferrure, bielles) [V] ; doorshaft1/2, hinges, hinge_fit (pieces reelles de TBM 700) [C] ; vues exterieures de F-HAHF, F-HBNV, N960PG [P]."""
import math
import numpy as np
from geo import *
from formes import *
import cotes_train as K
from peau_ventre import y_peau
import fonte as S

A0, A9, PLI, U_FENTE = K.A_AVANT, K.A_ARRIERE, K.A_JOINT_PORTE, K.FENTE_PORTE
CH = [tuple(A0 - (A0 - A9) * f for f in h) for h in K.CHARNIERES]             # bouts avant et arriere des trois charnieres
COTES = ((1, "G"), (-1, "D"))
LEVRE, PEAU, JEU = .14, .085, .03                                             # levre mince des panneaux, dont peau noire ; demi-jeu entre les deux bords libres [P]
TAN = math.tan(math.radians(K.PLI_PORTE))
BLANC, NOIR, ROUGE, LAQUE = "soute_blanc", "ventre_noir", "silicone_orange", "noir_brillant"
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
    Q = np.array(sections, float); m, n = Q.shape[:2]; per = np.r_[0, np.cumsum(np.linalg.norm(np.roll(Q[m // 2], -1, 0) - Q[m // 2], axis=1))]; lg = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q.mean(1), axis=0), axis=1))]; F, UV = [], []; bloc_, deb = 0, 0.0
    for i in range(m - 1):
        if lg[i + 1] - deb > 10.5 and i: bloc_ += 1; deb = lg[i]
        for j in range(n):
            k = (j + 1) % n; F.append((i * n + j, i * n + k, (i + 1) * n + k, (i + 1) * n + j)); a, b = per[j] + dec + 60 * bloc_, per[j + 1] + dec + 60 * bloc_
            UV.append([(a, lg[i] - deb), (b, lg[i] - deb), (b, lg[i + 1] - deb), (a, lg[i + 1] - deb)])
    for i, s in ((0, -1), (m - 1, 1)):
        q = [i * n + j for j in range(n)][::s]; c = Q[i].mean(0); e = norme(Q[i][1] - Q[i][0]); g = norme(np.cross(Q[i][1] - Q[i][0], Q[i][n // 2] - Q[i][0])); f = np.cross(g, e)
        F.append(tuple(q)); UV.append([(dec + 700 + 60 * s + (Q[i][t % n] - c) @ e, (Q[i][t % n] - c) @ f) for t in q])
    return Piece().ajoute(Q.reshape(-1, 3), F, UV, [fin] * (len(F) - 2) + [fin_bouts or fin] * 2)


# ------------------------------------------------------------------ panneau de porte
def profil_porte(c, a):
    """Dessin de l'interieur a l'abscisse a : (pied et arete de la rampe cote charniere, hauteur du plateau, hauteur pres de la ferrure)."""
    X = [66.68, 67.5, 71.0, 71.8, 78.4, 80.7]; f1 = np.interp(-a, X, [1.16, .90, .90, 1.16, 1.16, 2.32]); r1 = np.interp(-a, X, [1.60, 1.12, 1.12, 1.60, 1.60, 2.72])      # le plateau avance vers la charniere au droit de la ferrure [V]
    h = np.interp(-a, [76.55, 76.85], [.72, .64]) if c < 0 else np.interp(-a, [50.95, 51.30, 60.70, 61.70], [.58, .40, .40, .62])       # marche en travers du plateau : devant le phare a gauche, sur l'arriere a droite [V]
    return f1, r1, float(h), float(np.interp(-a, X[:4], [h, 1.15, 1.15, h]))


def porte(c):
    """Panneau : peau noire, levre mince tout autour, plateau a pans inclines, nez a alveoles, bout arriere plie avec sa fente, passages des charnieres."""
    m1, m2, q1, q2 = CH[1][0] + .025, CH[1][1] - .025, CH[2][0] + .025, CH[2][1] - .025; b = lambda x: A0 - x

    def passage(a1, a2, fin): return [(a1 + .055, .03, a1, 1, 0), (a1 - .055, .795, a1, 1, 0), (a1 - .18, .975, None, 1, 0), (a2 + .18, .975, None, 1, 0), (a2 + .055, .795, a2, 1, 0), (a2 - .055, .03, a2, 1, fin)]
    # files transversales : (abscisse, u du bord cote charniere, abscisse de ce bord, part de hauteur du plateau, file entiere ou limitee a la bande de charniere)
    L = [(b(.06), .21, None, 0, 1), (b(.93), .21, None, 0, 1), (b(1.06), .21, None, .055, 1), (b(2.03), .21, None, .936, 1), (b(2.17), .21, None, 1, 1), (-48.12, .21, -48.17, 1, 0), (-48.22, .03, -48.17, 1, 0)]
    L += [(a, .03, None, 1, 1) for a in ((-50.95, -51.30, -60.70, -61.70) if c > 0 else (-56.90,))] + passage(m1, m2, 1) + [(a, .03, None, 1, 1) for a in (-67.5, -71.0, -71.8) + (() if c > 0 else (-76.55, -76.85)) + (-78.4, PLI)]
    L += passage(q1, q2, 0) + [(-85.68, .03, None, 1, 1), (-85.82, .03, None, .9, 1), (-86.38, .03, None, .1, 1), (-86.52, .03, None, 0, 1), (A9, .03, A9 + .58, 0, 1)]
    nl, NC = len(L), 15; ip = next(i for i, q in enumerate(L) if q[0] == PLI); PL = [i for i, q in enumerate(L) if q[4]]; sommets, G = [], {}                # G[(file, colonne)] : indice ; colonne "D" : bord droit de la fente

    def som(cle, u, a, v): G[cle] = len(sommets); sommets.append((u, a, v))
    for i, (a, u0, a_, g, plein) in enumerate(L):
        f1, r_, h, hf = profil_porte(c, a); uf = xch(a) - JEU; e2, p2 = uf - 1.45, uf - .72; H = h - LEVRE; Hf = hf - LEVRE; s1 = .05 / (r_ - f1); s2 = .05 / (p2 - e2)
        S_ = max(.55, u0 + .055) if a > -79 else U_FENTE if i == ip else U_FENTE - .025; T_ = (u0 + S_) / 2 if a > -79 else max(.9, u0 + .22)
        u = [u0, T_, S_, f1 - .07, f1 + .05, r_ - .05, r_ + .07, 2.95, 3.65, e2 - .07, e2 + .05, p2 - .05, p2 + .07, uf - .13, uf]; hh = [0, 0, 0, 0, s1 * Hf, (1 - s1) * Hf, Hf, Hf, H, H, (1 - s2) * H, s2 * H, 0, 0, 0]
        for k in range(NC if plein else 3):
            uk, ak = u[k], a_ if k == 0 and a_ is not None else a
            if k == 14: ak += -.13 if i == 0 else .15 if i == nl - 1 else 0                              # coins du bord libre
            if k == 1 and i == nl - 1: uk, ak = 1.40, -86.85                                               # coin arriere entaille puis chanfreine [V]
            som((i, k), uk, ak, LEVRE + min(hh[k], g * (Hf if k < 8 else H)))
        if plein and i > ip: som((i, "D"), U_FENTE + .025, a, LEVRE)
        elif plein: G[(i, "D")] = G[(i, 2)]
    der = nl - 1; col = lambda i, k: G[(i, "D" if k == 2 else k)]
    bord = [G[(0, k)] for k in range(NC)] + [G[(i, 14)] for i in PL[1:]] + [col(der, k) for k in range(13, 1, -1)] + [G[(i, "D")] for i in PL[-2::-1] if i > ip] + [G[(ip, 2)]] + [G[(i, 2)] for i in range(ip + 1, nl)] + [G[(der, 1)], G[(der, 0)]] + [G[(i, 0)] for i in range(nl - 2, 0, -1)]
    # alveoles du nid d'abeilles du nez, qui marquent la rampe avant : trois colonnes en quinconce, neuf rangs [P]
    ia, ka, kb, nr, nc_, d_ = 2, 6, 9, 9, 3, .060 if c > 0 else .050; nu, nt = 4 * nr, 4 * nc_; P0, P1, P2, P3 = (np.array(sommets[G[q]]) for q in ((ia, ka), (ia, kb), (ia + 1, ka), (ia + 1, kb))); AL = np.zeros((nt + 1, nu + 1), int); coins = {(0, 0): G[(ia, ka)], (0, nu): G[(ia, kb)], (nt, 0): G[(ia + 1, ka)], (nt, nu): G[(ia + 1, kb)]}
    pente = norme([P2[2] - P0[2], P0[1] - P2[1]])
    for t in range(nt + 1):
        for s in range(nu + 1):
            if (t, s) in coins: AL[t, s] = coins[(t, s)]; continue
            x, y = s / nu, t / nt; p = (P0 * (1 - x) + P1 * x) * (1 - y) + (P2 * (1 - x) + P3 * x) * y; j = t // 4; z = s + 2 * (j % 2); q = 0.0 if not 0 < s < nu else d_ * (math.sin(math.pi * z / 4) * math.sin(math.pi * t / 4)) ** 2 * (1 - .4 * ((7 * (z // 4) + 5 * j) % 5) / 4)
            AL[t, s] = len(sommets); sommets.append(p - q * np.array([0, pente[0], pente[1]]))
    Q = np.array(sommets); ns = len(Q); plan = Q[:, :2]; F = []; AL = AL.tolist()
    for i in range(nl - 1):                                                                              # bande de charniere, toutes les files
        for k in (0, 1): F.append((G[(i, k)], G[(i, k + 1)], G[(i + 1, k + 1)], G[(i + 1, k)]))
    for n_, (i, j) in enumerate(zip(PL[:-1], PL[1:])):                                                    # corps du panneau, entre files entieres
        if i < ip: F += couture([G[(r, 2)] for r in range(i, j + 1)], [G[(i, 3)], G[(j, 3)]], plan)
        else: F.append((col(i, 2), G[(i, 3)], G[(j, 3)], col(j, 2)))
        for k in range(3, NC - 1):
            q = (G[(i, k)], G[(i, k + 1)], G[(j, k + 1)], G[(j, k)])
            if i == ia and ka <= k < kb: continue
            if i == ia and k == ka - 1: F += couture([q[0], q[3]], [r[0] for r in AL], plan); continue
            if i == ia and k == kb: F += couture([r[nu] for r in AL], [q[1], q[2]], plan); continue
            if i in (ia - 1, ia + 1) and ka <= k < kb:
                if k == ka: F += couture([G[(ia - 1, r)] for r in range(ka, kb + 1)], AL[0], plan) if i < ia else couture(AL[nt], [G[(j, r)] for r in range(ka, kb + 1)], plan)
                continue
            coin = 0 if 3 <= k < 6 else 1 if 9 <= k < 12 else None; avant = 1 <= i <= 3; arriere = -86.5 < L[i][0] < -85.6
            if coin is not None and (avant or arriere): F += [(q[0], q[1], q[2]), (q[0], q[2], q[3])] if (coin == 0) == avant else [(q[0], q[1], q[3]), (q[1], q[2], q[3])]
            else: F.append(q)
    F += [(AL[t][s], AL[t][s + 1], AL[t + 1][s + 1], AL[t + 1][s]) for t in range(nt) for s in range(nu)]
    # contour rentre de 0,02 : les faces s'arretent la, le chant porte les chanfreins
    B2 = [tuple(Q[j, :2]) for j in bord]; dedans = np.array(rentre(B2, .02)) if aire(B2) > 0 else np.array(rentre(B2[::-1], .02))[::-1]
    flap = {G[(i, k)] for i in PL if i > ip for k in list(range(3, NC)) + ["D"]}; P = lambda j, u, a, v: pt(c, u, v - (TAN * max(0.0, PLI - a) if j in flap else 0.0), a); W = Q.copy()
    for j, q in zip(bord, dedans): W[j, :2] = q
    ile = lambda a: int(np.searchsorted([51.35, 61.75, 71.85, 80.75], -a)); piece = Piece()

    def nappe(F, V, fin, dec):
        UV = [[(W[j, 0] + 60 * ile(np.mean([W[t, 1] for t in f])), dec - W[j, 1]) for j in f] for f in F]; u_ = sorted({j for f in F for j in f}); n_ = {j: i for i, j in enumerate(u_)}; return [V[j] for j in u_], [[n_[j] for j in f] for f in F], UV, fin
    V = [P(j, W[j, 0], W[j, 1], W[j, 2]) for j in range(ns)]; piece.ajoute(*nappe(F, V, BLANC, 0))
    # peau exterieure : memes bords, trois files suffisent au milieu
    Fe = []; cols = lambda i: list(range(3, NC)) if i in (0, der) else [3, 8, 14]
    for i in range(nl - 1): g0, g1 = ([G[(r, k)] for k in ((0, 1, 2) if r in (0, der) else (0, 2))] for r in (i, i + 1)); Fe += couture(g0, g1, plan) if len(g0) != len(g1) else [(g0[0], g0[1], g1[1], g1[0])]
    for i, j in zip(PL[:-1], PL[1:]):
        if i < ip: Fe += couture([G[(r, 2)] for r in range(i, j + 1)], [G[(i, 3)], G[(j, 3)]], plan); d0, d1 = [G[(i, k)] for k in cols(i)], [G[(j, k)] for k in cols(j)]
        else: d0, d1 = [col(i, k) for k in [2] + cols(i)], [col(j, k) for k in [2] + cols(j)]
        Fe += couture(d0, d1, plan) if len(d0) != len(d1) else [(d0[n], d0[n + 1], d1[n + 1], d1[n]) for n in range(len(d0) - 1)]
    Ve = [P(j, W[j, 0], W[j, 1], 0.0) for j in range(ns)]; piece.ajoute(*nappe(Fe, Ve, NOIR, 200))
    # chant : chanfrein, peau noire, ame blanche, chanfrein
    m = len(bord); an = [[Ve[j] for j in bord], [P(j, *Q[j, :2], .02) for j in bord], [P(j, *Q[j, :2], PEAU) for j in bord], [P(j, *Q[j, :2], Q[j, 2] - .02) for j in bord], [V[j] for j in bord]]
    dz = [0, .028, .008 + PEAU, LEVRE - .012, LEVRE + .016]; Fc, Uc, Mc = [], [], []; arc, dec = 0.0, 3000.0
    for i in range(m):
        j = (i + 1) % m; l = max(math.dist(an[1][i], an[1][j]), 1e-4)
        if arc > 9.5 or (l > 9 and arc > 0): arc = 0.0; dec += 40.0
        for r in range(4): Fc.append((r * m + i, r * m + j, (r + 1) * m + j, (r + 1) * m + i)); Uc.append([(dec + arc, dz[r]), (dec + arc + l, dz[r]), (dec + arc + l, dz[r + 1]), (dec + arc, dz[r + 1])]); Mc.append(NOIR if r < 2 else BLANC)
        arc += l
    piece.ajoute(np.vstack([np.array(q) for q in an]), Fc, Uc, Mc)
    return lisse(piece.T(ouvre(c)), 40)


# ------------------------------------------------------------------ quincaillerie
def vis(r=.125, h=.07, n=9, fin="cadmium_jaune"):
    """Vis a tete bombee avec son empreinte, base en z = 0."""
    return revolution([(-.02, 0), (-.02, r), (h * .5, r * .90), (h, r * .50), (h * .4, r * .36), (h * .4, 0)], n, fin, seuil=50)


def boulon(plat, h, fil=0.0, sort=0.0, fin="visserie", rond=0.0, fin_fil=None, n=8):
    """Tete ou ecrou six pans, base en z = 0 ; rond : rayon de la rondelle ; fil, sort : rayon et depassement du bout filete."""
    e = .035 if rond else 0.0; p = propre(six_pans(plat, h, fin=fin, z0=e - .02))
    if rond: p = p + revolution([(-.02, 0), (-.02, rond), (e, rond), (e, 0)], 12, fin)
    if fil: z = e + h - .02; p = p + revolution([(z - .03, 0), (z - .03, fil), (z + sort - .03, fil), (z + sort, fil - .03), (z + sort, 0)], n, fin_fil or fin)
    return p


def mastic(r, h=.09, n=10): return revolution([(-.02, 0), (-.02, r), (h * .55, r * .86), (h, r * .58), (h, 0)], n, "mastic_noir", seuil=60)


def partage(l, h):
    """Noeuds d'une charniere de longueur l, distances depuis son bout avant : ceux de la porte (deux demis aux bouts, deux entiers), ceux de la lame fixe (trois) [C]."""
    w = (l - 2 * h) / 5; t = [0, h, h + w, h + 2 * w, h + 3 * w, h + 4 * w, l - h, l]; q = [(t[i] + (.012 if i else 0), t[i + 1] - (.012 if i < 6 else 0)) for i in range(7)]; return q[::2], q[1::2]


H_NOEUD, R_NOEUD = (.28, .30, .30), (.17, .18, .18)                           # demi-noeuds des bouts et rayons, par charniere


def lames(c):
    """Lames de charniere solidaires de la porte : crochets noirs et lame claire a l'avant, lames encastrees au milieu et a l'arriere."""
    P = []; A = lambda p, a, ordre="UDV", at=(0, 0, 0): P.append(pose(p, c, a, ordre, at))
    # avant : la peau noire s'evase et enveloppe le noeud ; lame claire tangente au noeud, chant avant noir coupe en biais, trois boulons dores [P]
    r = R_NOEUD[0]; q = [(.76, .03), (.76, -.002), (.60, -.012), (.45, -.036), (.30, -.078), (.15, -.138)] + [(r * math.cos(math.radians(t)), r * math.sin(math.radians(t))) for t in range(270, 89, -20)] + [(.26, .165), (.26, .03)]
    for b0, b1 in partage(3.12, H_NOEUD[0])[0]: A(peint(extrusion(q, -min(b1, 3.09), -max(b0, .045), fin=LAQUE, fin_cote=NOIR), lambda x, y, z: y > .155 and x > .05, BLANC), A0, "UVD")
    A(extrusion([(.10, .090), (.10, .178), (1.01, .178), (.89, .090)], -.075, -.032, fin=LAQUE), A0, "UVD")
    A(bloc(adouci([(.20, -.055), (1.0, -.055), (1.03, -.30), (1.03, -3.06), (.20, -3.06)], [0, 0, .1, .10, 0], 45), .10, .172, c=.018, fin=BLANC), A0)
    for x in (.50, 1.58, 2.66): A(revolution([(-.02, 0), (-.02, .112), (.115, .112), (.135, .092), (.135, .056), (.07, .046), (.07, 0)], 12, "cadmium_jaune"), A0, at=(.55, -x, .172))
    for u in (1.055, 1.084): A(balaye(np.array([(u, .146, -.72), (u - .004, .147, -1.8), (u - .006, .146, -2.95)]), .013, 5, "mastic_creme"), A0, "UVD")          # deux filets de mastic paralleles, sous la lame [P]
    # milieu et arriere : lame affleurante et peinte en noir dehors, plaque debordante dedans
    for k in (1, 2):
        a, l, r = CH[k][0], CH[k][0] - CH[k][1], R_NOEUD[k]
        q = [(.30, .02), (.30, .145)] + cercle(0, 0, r, 12, math.degrees(math.asin(.145 / r)), 360 + math.degrees(math.asin(.02 / r)))
        for b0, b1 in partage(l, H_NOEUD[k])[0]: A(peint(extrusion(q, -b1, -b0, fin=BLANC), lambda x, y, z: y < .03 or x < -.06, NOIR), a, "UVD")
        A(peint(extrusion([(.26, .005), (.79, .005), (.955, -.16), (.955, .16 - l), (.79, -l - .005), (.26, -l - .005)], .012, .15, fin=BLANC), lambda x, y, z: z < .14, NOIR), a)
        A(bloc([(.24, .05), (.86, .05), (1.05, -.14), (1.05, .14 - l), (.86, -l - .05), (.24, -l - .05)] if k == 1 else adouci([(.24, .05), (1.05, .05), (1.05, -l - .05), (.24, -l - .05)], [0, .26, .26, 0]), .128, .182, c=.018, fin=BLANC), a)
        for x in (.42, l / 2, l - .42):
            if k == 1: A(vis(.15, .06, 9, "acier_phosphate"), a, at=(.66, -x, .182))
            else: A(mastic(.21, .07) + boulon(.31, .15, .085, .07, "acier_phosphate"), a, at=(.66, -x, .182))
            A(revolution([(.03, 0), (.03, .16), (-.002, .15), (.006, .055), (.006, 0)], 9, NOIR), a, at=(.66, -x, 0))                                              # tetes fraisees, a fleur dehors [C]
    return somme(P)


def fixes(c):
    """Lames fixes boulonnees sur le bord du puits, leurs trois noeuds et les axes brillants qui depassent."""
    P = []; A = lambda p, a, ordre="DVU", at=(0, 0, 0): P.append(pose(p, c, a, ordre, at, False))
    for k, (a, a1) in enumerate(CH):
        l = a - a1; r = R_NOEUD[k]; ht = (.95, 1.05 if c > 0 else .78, 1.10)[k]; vt = .42 if k == 2 else .27
        t0, t1 = math.degrees(math.acos(-.035 / r)), 360 + math.degrees(math.acos(.022 / r)); n = [(-.035, vt)] + cercle(0, 0, r, 12, t0, t1) + [(.022, vt)]
        for b0, b1 in partage(l, H_NOEUD[k])[1]: A(peint(extrusion(n, -b1, -b0, fin=BLANC), lambda x, y, z: x + y < .06, NOIR), a, "UVD")
        if k == 0: q = [(-.34, .205), (-.34, ht - .15), (-.49, ht), (-2.61, ht), (-2.76, ht - .15), (-2.76, .205)]
        elif k == 1: q = [(0, .205), (0, ht - .18), (-.18, ht), (.18 - l, ht), (-l, ht - .18), (-l, .205)]
        else: q = adouci([(.20, .215), (.20, ht), (-3.60, ht), (-3.60, .215)], [.43] * 4)
        A(bloc(q, -.04, .03, c=.018, fin=BLANC), a); A(extrusion(rentre(q, -.045), -.135, -.03, fin="mastic_noir"), a)
        for x in ((-.66, -2.44), (-.42, .42 - l), (-.24, -3.16))[k]:
            if k == 2: A(mastic(.34, .10, 12) + boulon(.46, .22, .13, .12, "acier_phosphate"), a, at=(x, .66, .03))
            else: A(vis(.15, .07, 9, "cadmium_jaune" if k == 0 else "acier_phosphate"), a, at=(x, .62 if ht > .9 else .50, .03))
        z0, z1, r = (-.012, -l - .02, .138) if k == 0 else (.13, -l - .16, .12); A(revolution([(z1, 0), (z1, r - .035), (z1 + .035, r), (z0 - .02, r), (z0, r - .02), (z0, 0)], 14 if k == 0 else 12, "acier_poli"), a, "UVD")
    return somme(P)


# ------------------------------------------------------------------ lattes vissees et joints
LATTES = [(-47.97, -62.65), (-66.72, -73.90), (-74.10, -81.27)]                # la latte est coupee devant chaque charniere, et une fois au milieu de son troncon arriere [V]
VIS_LATTE = [[A0 - b for b in (3.20, 4.75, 6.28, 7.80, 9.30, 10.82, 12.35, 14.00, 15.46, 16.90)], list(np.linspace(-67.15, -73.45, 6)), list(np.linspace(-74.55, -80.80, 6))]


def latte(c):
    """Lattes en L vissees sur le bord interieur : ame plate contre la porte, aile debout cote charniere, coins ronds."""
    P = []; S_ = lambda um, vm, z: [(x, y, z) for x, y in ((.165, .20), (um, .20), (um, .25), (um - .02, .27), (.285, .27), (.250, .28), (.232, .31), (.225, .35), (.225, vm - .015), (.21, vm), (.18, vm), (.165, vm - .015))]
    for i, (a0, a1) in enumerate(LATTES):
        z0, z1 = le_long(c, a0), le_long(c, a1); av = [(.80, .55, 0)] if i == 2 else [(.60, .47, 0), (.72, .53, .05), (.80, .55, .16)]; ar = [(.80, .55, .16), (.72, .53, .05), (.60, .47, 0)]; n = max(1, math.ceil((z0 - z1) / 9.0))
        P.append(pose(voile([S_(u, v, z0 - e) for u, v, e in av] + [S_(.80, .55, z0 + (z1 - z0) * t / n) for t in range(1, n)] + [S_(u, v, z1 + e) for u, v, e in ar], BLANC), c, A0, "UVD"))
        for a in VIS_LATTE[i]: P.append(pose(vis(), c, a, at=(.52, 0, .27)))
    return somme(P)


def joint(c):
    """Joint tubulaire rouge le long de la charniere, ouvert a l'avant, avec sa semelle pincee sous la latte."""
    P = []; n = 12; R_ = lambda r, z: [(.045 + r * math.cos(2 * math.pi * i / n), .372 + r * math.sin(2 * math.pi * i / n), z) for i in range(n)]
    for a0, a1 in ((-47.86, -62.68), (-66.69, -81.29)):
        z0, z1 = le_long(c, a0), le_long(c, a1); q = voile([R_(.112, z0 - .6), R_(.112, z0)] + [R_(.155, z0 + (z1 - z0) * t / 2) for t in range(3)], ROUGE)
        P.append(pose(peint(q, lambda x, y, z: z0 - .61 < z < z0 - .05 and math.hypot(x - .045, y - .372) < .13, "caoutchouc_noir"), c, A0, "UVD"))
    for i, (a0, a1) in enumerate(((-48.14, -62.65),) + tuple(LATTES[1:])):
        z0, z1 = le_long(c, a0) + (.04 if i else 0), le_long(c, a1) - .04; S_ = lambda um, z: [(0.0, .12, z), (um, .12, z), (um, .215, z), (0.0, .215, z)]
        P.append(pose(voile([S_(.70, z0), S_(.82, z0 - .07), S_(.86, z0 - .18), S_(.86, (z0 + z1) / 2), S_(.86, z1 + .18), S_(.82, z1 + .07), S_(.70, z1)], ROUGE, dec=300), c, A0, "UVD"))
    return somme(P)


def poutre(c):
    """Corniere fixe qui raidit le bord du puits et porte les lames fixes ; plus basse et sans aile la ou passe la bielle de direction."""
    P = []; H_ = [(-.25, .32), (-.13, .32), (-.13, 1.12), (.28, 1.12), (.30, 1.14), (.30, 1.18), (.28, 1.20), (-.23, 1.20), (-.25, 1.18)]; B_ = [(-.25, .32), (-.13, .32), (-.13, .78), (-.15, .80), (-.23, .80), (-.25, .78)]
    for a0, a1, S_ in ((-45.35, -62.55, H_), (-62.57, -70.95, B_), (-70.97, -91.5, H_)):
        z0, z1 = le_long(c, a0), le_long(c, a1); n = max(1, math.ceil((z0 - z1) / 9.5)); P.append(pose(voile([[(x, y, z0 + (z1 - z0) * t / n) for x, y in S_] for t in range(n + 1)], BLANC), c, A0, "UVD", ouverte=False))
    return somme(P)


def equerre(c):
    """Petite equerre blanche fixe dans le coin avant du puits, avec ses rivets, son boulon transversal et la douille doree pendante [P]."""
    P = []; A = lambda p, ordre="UVD", at=(0, 0, 0): P.append(pose(p, c, A0, ordre, at, False))
    A(bloc([(-.05, .66), (.30, .66), (.36, .42), (.76, .42), (.76, 1.43), (.64, 1.55), (-.05, 1.55)], -3.06, -2.96, c=.02, fin=BLANC)); A(bloc([(-3.0, .46), (-3.55, .54), (-3.66, .66), (-3.66, 1.10), (-3.55, 1.22), (-3.0, 1.32)], .69, .77, c=.02, fin=BLANC), "DVU")
    for u, v in ((.12, 1.32), (.36, 1.22), (.58, 1.10)): A(vis(.075, .045, 8, "cadmium_jaune"), at=(u, v, -2.96))
    A(boulon(.31, .17, .085, .15, "cadmium_jaune", .19, "visserie"), "DVU", (-3.34, .82, .77))
    A(bloc([(.02, -2.98), (.02, -2.46), (.10, -2.36), (.32, -2.36), (.40, -2.46), (.40, -2.98)], 1.02, 1.09, c=.015, fin=BLANC), "UDV")
    A(revolution([(.42, 0), (.42, .07), (.45, .10), (.66, .10), (.66, .13), (.72, .13), (.72, .10), (1.04, .10), (1.04, 0)], 12, "cadmium_jaune"), "UDV", (.20, -2.62, 0))
    return somme(P)


# ------------------------------------------------------------------ ferrure de porte et bielles
def ferrure(c):
    """Base en U a quatre boulons noyes dans le mastic, deux bossages carres, axe acier avec tete, rondelle, ecrou et goupille [C]."""
    q = K.accroche(c); M = cadre(c, q[2], "DUV"); s = np.linalg.solve(M, np.r_[q, 1.0])[:3] - (0, 2.0, 1.80); P = []; A = lambda p, T=np.eye(4): P.append(p.T(T))           # axe de la chape en (0 ; 2,0 ; 1,80)
    A(bloc(rect(2.38, 1.83, .34, 0, 1.975, 30), 1.10, 1.412, c=.03, fin=BLANC))                                                                          # cale entre le plateau et la base [E]
    A(bloc(adouci([(-1.15, 1.10), (-.395, 1.10), (-.395, 2.23), (.395, 2.23), (.395, 1.10), (1.15, 1.10), (1.15, 2.85), (-1.15, 2.85)], [.36, .36, .08, .08, .36, .36, .30, .30], 30), 1.40, 1.50, c=.02, fin=BLANC))
    for g in (1, -1): A(bloc(rect(.84, .44, .03, g * .83, 2.0, 45), 1.48, 1.99, c=.03, fin=BLANC))
    for x in (.785, -.785):
        for y in (1.44, 2.50): A(mastic(.27, .07) + boulon(.36, .17, .10, .10, "acier_phosphate"), tra(x, y, 1.50))
    X = repere((0, 2.0, 1.80), (1, 0, 0), (0, 0, 1)); A(tige(-1.30, 1.30, .135, 12, "acier_nu") + tige(1.24, 1.36, .195, 14, "acier_nu") + tige(-1.32, -1.24, .215, 14, "visserie") + tige(-1.62, -1.30, .10, 8, "acier_nu") + propre(six_pans(.34, .16, fin="acier_nu", z0=-1.47)), X)
    A(goupille((-1.52, 1.78, 1.80), (0, 1, 0), .44, "acier_nu"))
    return somme(P).T(ouvre(c) @ M @ tra(*s))


def bielle(c):
    """Bielle de porte : languette articulee sur l'axe de la ferrure, rotule boulonnee, tige filetee et contre-ecrou, tube clair, bague et chape de bronze autour du levier."""
    p0, p1 = K._pt(ouvre(c), K.accroche(c)), np.array(K.bout_manivelle(c, 0)); l = float(np.linalg.norm(p1 - p0)); z = (p1 - p0) / l; d = axe(c, A0)[1]; x = norme(d - (d @ z) * z); y = np.cross(z, x); y = y if y[0] * c > 0 else -y
    M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = x, y, z, p0; P = []; A = lambda p, T=np.eye(4): P.append(p.T(M @ T))                     # x : axe de la ferrure ; y : dehors ; z : vers le levier
    A(extrusion(rect(.46, .42, .06, .04, 0, 45), -.36, .36, fin=BLANC), np.array([[0, 0, 1, 0], [0, 1, 0, 0], [1, 0, 0, 0], [0, 0, 0, 1.0]]))
    A(bloc([(-.4375, .14), (.4375, .14), (.4375, .88), (.28, 1.04), (-.28, 1.04), (-.4375, .88)], .10, .28, c=.02, fin=BLANC), np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, 1, 0, 0], [0, 0, 0, 1.0]]))
    Y = repere((0, 0, .72), (0, 1, 0), (0, 0, 1)); A(tige(-.10, .101, .27, 16, "acier_sombre", .03) + revolution([(-.145, 0), (-.145, .15), (-.09, .185), (.09, .185), (.11, 0)], 12, "bronze") + tige(.26, .42, .10, 8, "visserie") + six_pans_retourne(.36, .16, -.14) + propre(six_pans(.36, .15, fin="visserie", z0=.265)), Y)
    zt = l - 2.25; A(revolution([(.90, 0), (.90, .105), (1.80, .105), (1.80, 0)], 10, "acier_phosphate") + propre(six_pans(.36, .17, fin="visserie", z0=1.58, deux_faces=True)))
    A(revolution([(1.76, 0), (1.76, .125), (1.94, .18), (zt - .10, .18), (zt + .02, .15), (zt + .02, 0)], 16, "soute_blanc") + revolution([(zt, 0), (zt, .215), (zt + .11, .215), (zt + .11, 0)], 16, "bronze") + revolution([(zt + .08, 0), (zt + .08, .155), (l - 1.16, .155), (l - 1.0, .21), (l - .74, .21), (l - .74, 0)], 14, "bronze"))
    w = norme(np.array([1.0, 0, 0]) - z[0] * z); C = np.eye(4); C[:3, 0], C[:3, 1], C[:3, 2], C[:3, 3] = np.cross(w, z), z, w, p1; B = lambda p: P.append(p.T(C)); q = [(-.20, -.66), (.20, -.66)] + cercle(0, 0, .23, 8, -10, 190)      # chape : axe parallele au levier
    for s in (1, -1): B(bloc(q, .205, .305, c=.02, fin="bronze") if s > 0 else bloc(q, .205, .305, c=.02, fin="bronze").T(np.diag([1, 1, -1, 1.0])))
    B(boite((-.19, .19), (-.78, -.52), (-.300, .300), fin="bronze", chanfrein=.04)); B(tige(-.29, .29, .12, 10, "acier_nu")); B(boulon(.34, .15, .10, .10, "visserie").T(tra(0, 0, .305))); B(boulon(.34, .16, 0, 0, "visserie").T(tra(0, 0, -.305) @ rot("X", 180)))
    return somme(P)


def six_pans_retourne(plat, h, z, fin="visserie"): return propre(six_pans(plat, h, fin=fin)).T(tra(0, 0, z) @ rot("X", 180))


# ------------------------------------------------------------------ arbre, leviers, came
I4 = np.eye(4); X_LEV, X_CAM = K.MANIVELLE_X[-1], K.MANIVELLE_X[1]; RL = K.MANIVELLE_R
E_B = np.array([-math.cos(math.radians(10)), math.sin(math.radians(10)), 0]); N_B = np.array([math.sin(math.radians(10)), math.cos(math.radians(10)), 0]); L_B = 1.40; X_B = 3.80          # petits leviers de bout, 10 degres en avant du bras pendant [C]


def arbre():
    """Tube blanc de l'arbre et ses deux embouts tournant dans les rotules des attaches."""
    p = tige(-3.95, 3.95, K.R_ARBRE, 36, "train_blanc")
    p = p + revolution([(-4.02, 0), (-4.02, .40), (-4.15, .40), (-4.17, .38), (-4.17, .19), (-4.22, .19), (-4.22, 0)], 24, "train_blanc", fins=["train_blanc"] * 4 + ["acier_nu"] * 2) + revolution([(-4.20, 0), (-4.20, .29), (-4.60, .29), (-4.62, .27), (-4.62, .13), (-4.93, .13), (-4.96, .10), (-4.96, 0)], 20, "acier_poli")
    p = p + revolution([(4.02, 0), (4.02, .40), (4.15, .40), (4.17, .38), (4.17, 0)], 24, "train_blanc") + revolution([(4.15, 0), (4.15, .29), (4.84, .29), (4.86, .27), (4.86, .20), (4.92, .20), (4.92, .17), (5.02, .165), (5.02, .15), (5.10, .145), (5.10, .12), (5.24, .05), (5.24, 0)], 20, "acier_poli", seuil=30)
    return p.T(M_ARBRE)


def bouts():
    """Manchons d'extremite moules avec leur petit levier en fourche."""
    f = []
    for s in (1, -1):
        m = S.cylindre((0, 0, s * 3.20), (0, 0, s * 4.12), .50, .03); C = enveloppe([(0, 0, .40), (*(E_B * L_B)[:2], .235)], 24); bras = S.prisme(C, tra(0, 0, s * X_B), -.31, .31, .04)
        g = S.union(m, S.moins(bras, S.pave(repere(E_B * 1.62 + [0, 0, s * X_B], (0, 0, 1), E_B), 1.10, .9, .28, .03), r=.02), r=.10); g = S.moins(g, S.cylindre((0, 0, s * 4.0), (0, 0, s * 4.4), .445, .01)); f.append(g)
    return S.coule(S.union(*f), (-1.75, -.62, -4.2), (.62, .62, 4.2), "TRAPPE_BOUTS", triangles=1900, fin="train_blanc", M=M_ARBRE, pas=.04)


def traversant(x, ang, r, tete="train_blanc", ecrou_="train_blanc"):
    """Boulon qui traverse le manchon et l'arbre : tete six pans d'un cote, ecrou et bout filete de l'autre."""
    d = np.array([math.cos(math.radians(ang)), math.sin(math.radians(ang)), 0]); o = np.array([0, 0, x]); return boulon(.34, .15, fin=tete).T(repere(o + d * (r - .012), d, (0, 0, 1))) + boulon(.34, .18, .085, .13, ecrou_, 0, "visserie").T(repere(o - d * (r - .012), -d, (0, 0, 1)))


def boulons():
    """Boulonnerie de l'arbre : boulons des manchons, vis de butee et douilles de bronze des petits leviers."""
    P = []
    for s in (1, -1): P += [traversant(s * 3.36, 35, .50), traversant(s * 3.62, 125, .50, "visserie")]
    P += [traversant(-1.10, 48, .50), traversant(-1.32, 138, .50, "visserie", "visserie"), traversant(1.86, 62, .50, "visserie", "cadmium_jaune"), traversant(2.18, 152, .50)]
    for s in (1, -1):
        o = E_B * .80 + [0, 0, s * X_B]; R = repere(o, N_B, (0, 0, 1)); P += [boulon(.38, .15, .11, .20, "visserie").T(R @ tra(0, 0, .30)), propre(six_pans(.38, .18, fin="visserie", z0=.52)).T(R), revolution([(-.72, 0), (-.72, .07), (-.68, .10), (-.24, .10), (-.24, 0)], 8, "acier_phosphate").T(R)]
        q = E_B * L_B + [0, 0, s * X_B]; D = repere(q, (0, 0, s), E_B); P += [revolution([(-.36, 0), (-.36, .16), (-.29, .17), (-.29, 0)], 12, "acier_nu").T(D), tige(-.30, .30, .10, 8, "acier_nu").T(D), revolution([(.29, 0), (.29, .17), (.38, .17), (.40, .15), (.40, 0)], 14, "acier_nu").T(D)]
        t = norme([-.97, -.24, 0]); T = repere(q, t, (0, 0, 1)); P += [bloc(enveloppe([(0, 0, .17), (0, .40, .17)], 10), -.13, .13, c=.015, fin="acier_phosphate").T(repere(q, (0, 0, 1), np.cross(t, (0, 0, 1)))), revolution([(.36, 0), (.36, .31), (.38, .33), (.42, .33), (.44, .31), (.44, .21), (1.84, .21), (1.86, .195), (1.86, .165), (1.55, .165), (1.55, 0)], 16, "bronze", seuil=30).T(T)]
    return somme(P).T(M_ARBRE)


def levier():
    """Levier droit : boitier triangulaire moule, creux ouvert vers la gauche, oeil au bout."""
    x0, x1 = X_LEV - .06, -.85; C = enveloppe([(0, 0, .47), (-RL, 0, .31)], 28); n = norme([-(-1.47 - x1), 0, -3.25 + .52]) * -1; n = norme(np.array([-.62, 0, 2.75]) * np.array([1, 1, 1]))
    corps = S.inter(S.prisme(C, I4, x0, x1, .02), S.plan((-.52, 0, x1), n)); creux = S.prisme(adouci([(-.62, .375), (-.62, -.375), (-3.10, -.235), (-3.10, .235)], [.10, .10, .12, .12]), I4, x0 + .12, 1.0, .03)
    f = S.union(S.cylindre((0, 0, x0), (0, 0, x1), .50, .025), S.moins(corps, creux, r=.015), S.cylindre((-RL, 0, x0 - .02), (-RL, 0, x0 + .14), .29, .015), r=.05); f = S.moins(f, S.cylindre((-RL, 0, -3), (-RL, 0, 1), .125, .0))
    return S.coule(f, (-RL - .4, -.6, x0 - .1), (.6, .6, x1 + .1), "TRAPPE_LEVIER_D", triangles=1500, fin="train_blanc", M=M_ARBRE, pas=.035)


def piste():
    """Limites avant et arriere balayees par le galet dans le repere de l'arbre au repos : fonctions da(dy)."""
    r = .49; o = np.array(K.ARBRE[1:]); T = K.profil_came(120) - o; E = np.array([K.galet(f)[1:] - o for f in np.linspace(66, K.ENGAGE, 90)]); y = np.linspace(-.82, -5.4, 60)

    def bord(Q, s):
        out = []
        for t in y: d = np.abs(Q[:, 0] - t); k = d < r; out.append((Q[k, 1] + s * np.sqrt(r * r - d[k] ** 2)) @ [1] if k.sum() == 1 else (max if s > 0 else min)(Q[k, 1] + s * np.sqrt(r * r - d[k] ** 2)) if k.any() else np.nan)
        out = np.array(out); g = np.isfinite(out); return np.interp(-y, -y[g], out[g])
    return y, bord(np.vstack([T, E]), 1), bord(np.vstack([T, E]), -1)


def came():
    """Bras de came : canal ouvert en bas ou entre le galet de la jambe ; sa joue avant suit le lieu du galet, le galet la pousse et ferme les portes."""
    y, av, ar = piste(); k = (y >= -5.15); y, av, ar = y[k], av[k] + .004, ar[k] - .05; x0, x1, xm = 1.47, X_CAM + .05, X_CAM - .06; fa = list(zip(y, av)); fr = list(zip(y, ar)); haut = -.70
    dehors = [(p, q + .13) for p, q in fa]; joue_av = [(haut, fa[0][1])] + fa + dehors[::-1] + [(haut, dehors[0][1])]; kr = [q for q in fr if q[0] >= -4.45]; joue_ar = [(haut, kr[0][1])] + kr + [(p, q - .11) for p, q in kr[::-1]] + [(haut, kr[0][1] - .11)]
    flanc = [(.33, .33)] + [(haut + .13, dehors[0][1])] + dehors + [(-4.72, 2.28), (-3.95, 1.12)] + cercle(-RL, 0, .37, 8, 90 + 72, 300)[1:] + [(-.10, -.47)]; coupe = lambda p, x: S.plan((p, 0, x), norme([-.595, 0, -.803]))
    f = S.union(S.prisme(flanc[::-1], I4, xm, x1, .02), S.inter(S.prisme(joue_av, I4, x0, x1 - .005, .02), coupe(-4.35, x0), r=.03), S.inter(S.prisme(joue_ar, I4, x0 + .13, x1 - .005, .02), coupe(-3.75, x0 + .13), r=.03), r=.045)
    toit = S.prisme([(haut, kr[0][1] - .11), (haut, dehors[0][1]), (haut + .13, dehors[0][1]), (haut + .13, kr[0][1] - .11)], I4, x0 + .10, x1 - .005, .02)
    ner1 = S.prisme([(-.16, .30), (haut + .13, kr[0][1] - .08), (haut + .02, kr[0][1] - .08), (-.27, .30)], I4, x0 + .13, x1 - .005, .02); ner2 = S.prisme([(-.42, .15), (kr[-1][0] + .35, kr[-1][1] - .15), (kr[-1][0] + .25, kr[-1][1] - .06), (-.50, .05)], I4, 2.05, x1 - .005, .02)
    col = S.cylindre((0, 0, 1.62), (0, 0, 2.66), .50, .025); f = S.union(f, S.union(toit, ner1, ner2, S.cylindre((0, 0, 1.70), (0, 0, x1), .50, .02), col, r=.045), r=.05); f = S.moins(f, S.cylindre((-RL, 0, 0), (-RL, 0, 4), .125, .0))
    return S.coule(f, (-5.35, -.8, 1.35), (.6, 4.6, 2.95), "TRAPPE_CAME", triangles=2700, fin="acier_sombre", M=M_ARBRE, pas=.04, zones=[(S.cylindre((0, 0, 1.5), (0, 0, 2.60), .56, .0), "train_blanc")])


def patin():
    """Tampon de caoutchouc sombre, dechire, colle au bas arriere de la porte droite [V]."""
    c = -1; q = [(4.62, -83.15), (4.60, -84.10), (4.72, -84.62), (4.66, -85.05), (4.84, -85.32), (5.08, -84.95), (5.06, -84.30), (5.13, -83.60), (5.10, -83.12)]; f = lambda u, a, z: pt(c, u, profil_porte(c, a)[2] - TAN * (PLI - a) - .02 + z, a)
    p = bloc(q, 0, .075, c=.025, fin="caoutchouc_noir"); p.v = np.array([f(u, a, z) for u, a, z in p.v]); return p.T(ouvre(c))


# ------------------------------------------------------------------ liste des pieces et decor
def pieces():
    R = []

    def met(p, nom, os_, libelle, ref, eclate, niv, densite=1.0): R.append(dict(p=p, nom="TRAPPE_" + nom, os_=os_, atlas="S", densite=densite, eclate=eclate, niv=niv, ref=ref, libelle=libelle))
    for c, n in COTES:
        cote, de = ("gauche", "G") if c > 0 else ("droite", "D")
        met(porte(c), "PORTE_" + n, "PORTE_" + n, "Trappe %s : panneau composite, peau noire dehors, plateau blanc dedans, bout arrière plié vers l'extérieur" % cote, "[P] [V]", (7 * c, -5, 0), 5)
        met(lames(c), "LAMES_" + n, "PORTE_" + n, "Lames de charnière de la trappe %s : crochets noirs à l'avant, lames boulonnées au milieu et à l'arrière" % cote, "[P] [C]", (5 * c, -1, 0), 4)
        met(latte(c), "LATTE_" + n, "PORTE_" + n, "Lattes vissées de la trappe %s, elles pincent le joint" % cote, "[P] [V]", (3 * c, -2, 0), 4)
        met(joint(c), "JOINT_" + n, "PORTE_" + n, "Joint tubulaire rouge de la trappe %s" % cote, "[P] [V]", (4 * c, -1.5, 0), 4, .7)
        met(ferrure(c), "FERRURE_" + n, "PORTE_" + n, "Ferrure de la trappe %s, où s'attache sa bielle : base en U, deux bossages et axe d'acier" % cote, "[C] [V]", (2 * c, -3, 0), 3)
        met(bielle(c), "BIELLE_" + n, "BIELLE_PORTE_" + n, "Bielle de la trappe %s, de l'arbre de commande à la porte" % cote, "[V] [C]", (2 * c, 0, 3), 2)
        met(fixes(c), "CHARNIERES_" + n, "FIXE", "Trois charnières %s : lames fixes, nœuds et axes" % ("gauches" if c > 0 else "droites"), "[C] [V]", (4 * c, 2, 0), 3)
        met(poutre(c), "POUTRE_" + n, "FIXE", "Cornière fixe du bord %s du puits" % cote.replace("droite", "droit"), "[E]", (6 * c, 3, 0), 1, .7)
        met(equerre(c), "EQUERRE_" + n, "FIXE", "Équerre avant %s, avec son boulon et sa douille dorés" % cote, "[P]", (3 * c, 3, 3), 2)
    met(patin(), "PATIN", "PORTE_D", "Tampon de caoutchouc de la trappe droite", "[V]", (-5, -4, -2), 4)
    met(arbre(), "ARBRE", "ARBRE_PORTES", "Arbre de commande des trappes et ses embouts", "[C] [V]", (0, 3, 0), 1)
    met(bouts(), "BOUTS", "ARBRE_PORTES", "Manchons d'extrémité de l'arbre et leurs petits leviers", "[C]", (0, 5, 0), 1)
    met(boulons(), "BOULONS", "ARBRE_PORTES", "Boulons de l'arbre, vis de butée et douilles de bronze", "[C]", (0, 6, 0), 1)
    met(levier(), "LEVIER_D", "ARBRE_PORTES", "Levier triangulaire de la trappe droite", "[C] [V]", (-3, 4, 0), 2)
    met(came(), "CAME", "ARBRE_PORTES", "Bras de came : le galet de la jambe le pousse et ferme les trappes", "[C] [P]", (4, 4, 0), 2)
    return R


def _decor():
    a, u = -48.575, 3.37; O = ouvre(-1); o = K._pt(O, pt(-1, u, profil_porte(-1, a)[2], a)); n = O[:3, :3] @ np.array([0, 1.0, 0]); return dict(nom="placard_remorquage", sur="TRAPPE_PORTE_D", o=tuple(float(q) for q in o), n=tuple(float(q) for q in n), x=(0, 0, -1), l=2.55, h=1.90, forme="rect", libelle="Consigne de remorquage : ne pas braquer la roue de plus de 28 degrés", ref="[O] [P]")


DECORS = [_decor()]
