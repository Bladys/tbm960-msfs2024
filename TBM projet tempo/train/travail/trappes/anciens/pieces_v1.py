# -*- coding: utf-8 -*-
"""Trappes du train avant du TBM 960 et leur commande (module trappes, atlas S).

Reperes de travail :
  porte FERMEE, (u, v, a) : u = distance a la ligne de charniere vers le milieu, v = hauteur au-dessus de la peau exterieure (vers l'interieur du puits), a = axe de l'avion ;
     pt(c, u, v, a) donne le point H, c = +1 trappe gauche, -1 trappe droite ; tout ce qui appartient a une porte est ensuite ouvert par K.m_porte(c, K.ouverture(c)) ;
  cadre(c, a, ordre) : repere rectiligne pose sur l'axe de charniere, pour la quincaillerie ;
  arbre : (dy, da, x), origine sur K.ARBRE.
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
BLANC, NOIR, ROUGE = "soute_blanc", "ventre_noir", "silicone_orange"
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


M_ARBRE = np.eye(4); M_ARBRE[:3, :3] = [[0, 0, 1], [1, 0, 0], [0, 1, 0]]; M_ARBRE[:3, 3] = K.ARBRE      # (dy, da, x) -> H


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


def voile(sections, fin, fin_bouts=None, fins=None, dec=0.0):
    """Volume ferme qui passe par des sections de meme nombre de sommets (tableaux (n, 3)) ; fins : une finition par cote de la section."""
    Q = np.array(sections, float); m, n = Q.shape[:2]; per = np.r_[0, np.cumsum(np.linalg.norm(np.roll(Q[m // 2], -1, 0) - Q[m // 2], axis=1))]; lg = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q.mean(1), axis=0), axis=1))]; F, UV, Mt = [], [], []; bloc_, deb = 0, 0.0
    for i in range(m - 1):
        if lg[i + 1] - deb > 10.5 and i: bloc_ += 1; deb = lg[i]
        for j in range(n):
            k = (j + 1) % n; F.append((i * n + j, i * n + k, (i + 1) * n + k, (i + 1) * n + j)); a, b = per[j] + dec + 60 * bloc_, per[j + 1] + dec + 60 * bloc_
            UV.append([(a, lg[i] - deb), (b, lg[i] - deb), (b, lg[i + 1] - deb), (a, lg[i + 1] - deb)]); Mt.append(fins[j] if fins else fin)
    for i, s in ((0, -1), (m - 1, 1)):
        q = [i * n + j for j in range(n)][::s]; c = Q[i].mean(0); e = norme(Q[i][1] - Q[i][0]); g = norme(np.cross(Q[i][1] - Q[i][0], Q[i][n // 2] - Q[i][0])); f = np.cross(g, e)
        F.append(tuple(q)); UV.append([(dec + 700 + 60 * s + (Q[i][t % n] - c) @ e, (Q[i][t % n] - c) @ f) for t in q]); Mt.append(fin_bouts or fin)
    return Piece().ajoute(Q.reshape(-1, 3), F, UV, Mt)


# ------------------------------------------------------------------ panneau de porte
def profil_porte(c, a):
    """Dessin de l'interieur a l'abscisse a : (pied et arete de la rampe cote charniere, hauteur du plateau, hauteur pres de la ferrure)."""
    f1 = np.interp(-a, [66.68, 67.5, 71.0, 71.8, 78.4, 80.7], [1.16, .90, .90, 1.16, 1.16, 2.32]); r1 = np.interp(-a, [66.68, 67.5, 71.0, 71.8, 78.4, 80.7], [1.60, 1.12, 1.12, 1.60, 1.60, 2.72])      # le plateau avance vers la charniere au droit de la ferrure [V]
    h = np.interp(-a, [76.55, 76.85], [.72, .64]) if c < 0 else np.interp(-a, [50.95, 51.30, 60.70, 61.70], [.58, .40, .40, .62])       # marche en travers du plateau : devant le phare a gauche, sur l'arriere a droite [V]
    return f1, r1, float(h), float(np.interp(-a, [66.68, 67.5, 71.0, 71.8], [h, 1.15, 1.15, h]))


def porte(c):
    """Panneau : peau noire, levre mince tout autour, plateau a pans inclines, nez a alveoles, bout arriere plie avec sa fente, passages des charnieres."""
    m1, m2, r1, r2 = CH[1][0] + .025, CH[1][1] - .025, CH[2][0] + .025, CH[2][1] - .025; b = lambda x: A0 - x
    # (abscisse de la file, u du bord cote charniere, abscisse de ce bord, part de hauteur du plateau)
    L = [(b(.06), .21, None, 0), (b(.93), .21, None, 0), (b(1.06), .21, None, .055), (b(2.03), .21, None, .936), (b(2.17), .21, None, 1), (-48.12, .21, -48.17, 1), (-48.22, .03, -48.17, 1), (-50.95, .03, None, 1), (-51.30, .03, None, 1), (-60.70, .03, None, 1), (-61.70, .03, None, 1),
         (m1 + .055, .03, m1, 1), (m1 - .055, .795, m1, 1), (m1 - .18, .975, None, 1), (m2 + .18, .975, None, 1), (m2 + .055, .795, m2, 1), (m2 - .055, .03, m2, 1), (-67.5, .03, None, 1), (-71.0, .03, None, 1), (-71.8, .03, None, 1), (-76.55, .03, None, 1), (-76.85, .03, None, 1), (-78.4, .03, None, 1), (PLI, .03, None, 1),
         (r1 + .055, .03, r1, 1), (r1 - .055, .795, r1, 1), (r1 - .18, .975, None, 1), (r2 + .18, .975, None, 1), (r2 + .055, .795, r2, 1), (r2 - .055, .03, r2, 1), (-85.68, .03, None, 1), (-85.82, .03, None, .9), (-86.38, .03, None, .1), (-86.52, .03, None, 0), (A9, .03, A9 + .58, 0)]
    if c < 0: L = [q for q in L if q[0] not in (-50.95, -51.30, -60.70, -61.70)][:]; L.insert(7, (-55.4, .03, None, 1))
    else: L = [q for q in L if q[0] not in (-76.55, -76.85)]
    nl, NC = len(L), 15; ip = next(i for i, q in enumerate(L) if q[0] == PLI); Ua = np.zeros((nl, NC, 3)); Ub = np.zeros((nl, 3))     # Ua : (u, a, hauteur) ; Ub : bord droit de la fente
    for i, (a, u0, a0, g) in enumerate(L):
        f1, r_, h, hf = profil_porte(c, a); uf = xch(a) - JEU; e2, p2 = uf - 1.45, uf - .72; H = h - LEVRE; Hf = hf - LEVRE; s1 = .05 / (r_ - f1); s2 = .05 / (p2 - e2)
        S_ = max(.55, u0 + .055) if a > -79 else U_FENTE if i == ip else U_FENTE - .025; T_ = (u0 + S_) / 2 if a > -79 else max(.9, u0 + .22)
        u = [u0, T_, S_, f1 - .07, f1 + .05, r_ - .05, r_ + .07, 2.95, 3.65, e2 - .07, e2 + .05, p2 - .05, p2 + .07, uf - .13, uf]; hh = [0, 0, 0, 0, s1 * Hf, (1 - s1) * Hf, Hf, Hf, H, H, (1 - s2) * H, s2 * H, 0, 0, 0]
        for k in range(NC): Ua[i, k] = u[k], a0 if k == 0 and a0 is not None else a, LEVRE + min(hh[k], g * (Hf if k < 8 else H))
        Ub[i] = U_FENTE + .025, a, LEVRE
    Ua[0, 14, 1] -= .13; Ua[-1, 14, 1] += .15; Ua[-1, 1] = 1.40, -86.85, LEVRE                               # coins du bord libre ; coin arriere entaille puis chanfreine [V]
    sommets, cle = [], {}

    def som(i, k, cote=""):
        q = (i, k, "R" if k == 2 and i > ip and cote == "R" else "")
        if q not in cle: cle[q] = len(sommets); sommets.append(Ub[i] if q[2] else Ua[i, k])
        return cle[q]
    G = [[som(i, k) for k in range(NC)] for i in range(nl)]; GD = [[som(i, k, "R") for k in range(NC)] for i in range(nl)]
    bord = G[0][:] + [G[i][14] for i in range(1, nl)] + [GD[-1][k] for k in range(13, 1, -1)] + [GD[i][2] for i in range(nl - 2, ip, -1)] + [G[ip][2]] + [G[i][2] for i in range(ip + 1, nl)] + [G[-1][1], G[-1][0]] + [G[i][0] for i in range(nl - 2, 0, -1)]
    # alveoles du nid d'abeilles du nez, qui marquent la rampe avant : trois colonnes, neuf rangs [P]
    ia, ka, kb, nr, nc_, d_ = 2, 6, 9, 9, 3, .042 if c > 0 else .034; nu, nt = 4 * nr, 4 * nc_; P0, P1, P2, P3 = (np.array(Ua[i, k]) for i, k in ((ia, ka), (ia, kb), (ia + 1, ka), (ia + 1, kb))); AL = np.zeros((nt + 1, nu + 1), int); coins = {(0, 0): G[ia][ka], (0, nu): G[ia][kb], (nt, 0): G[ia + 1][ka], (nt, nu): G[ia + 1][kb]}
    n_u, n_a, n_h = norme(np.cross([1.0, 0, 0], [0, -(L[ia][0] - L[ia + 1][0]), P2[2] - P0[2]])) * -1
    for t in range(nt + 1):
        for s in range(nu + 1):
            x, y = s / nu, t / nt; p = (P0 * (1 - x) + P1 * x) * (1 - y) + (P2 * (1 - x) + P3 * x) * y; q = d_ * (math.sin(math.pi * s / 4) * math.sin(math.pi * t / 4)) ** 2 * (1 - .35 * ((7 * (s // 4) + 5 * (t // 4)) % 5) / 4)
            if (t, s) in coins: AL[t, s] = coins[(t, s)]; continue
            AL[t, s] = len(sommets); sommets.append(p + q * np.array([0, n_a, -abs(n_h)]))
    Q = np.array(sommets); ns = len(Q); plan = Q[:, :2]
    # faces de l'interieur : quadrilateres, coupes suivant l'arete dans les coins des rampes
    F = []; av, ar = 1, next(i for i, q in enumerate(L) if q[3] == .9) - 1
    for i in range(nl - 1):
        for k in range(NC - 1):
            q = (G[i][k], G[i][k + 1], G[i + 1][k + 1], G[i + 1][k]) if k < 2 else (GD[i][k], GD[i][k + 1], GD[i + 1][k + 1], GD[i + 1][k])
            if i == ia and ka <= k < kb: continue
            if i == ia and k == ka - 1: F += couture([q[0], q[3]], [int(x) for x in AL[:, 0]], plan); continue
            if i == ia and k == kb: F += couture([int(x) for x in AL[:, nu]], [q[1], q[2]], plan); continue
            if i in (ia - 1, ia + 1) and ka <= k < kb:
                if k == ka: r = [int(x) for x in AL[0 if i < ia else nt]]; F += couture(G[ia - 1][ka:kb + 1], r, plan) if i < ia else couture(r, G[ia + 2][ka:kb + 1], plan)
                continue
            coin = 0 if 3 <= k < 6 else 1 if 9 <= k < 12 else None
            if coin is not None and (av <= i <= 3 or ar <= i <= ar + 3): F += [(q[0], q[1], q[2]), (q[0], q[2], q[3])] if (coin == 0) == (i <= 3) else [(q[0], q[1], q[3]), (q[1], q[2], q[3])]
            else: F.append(q)
    F += [(int(AL[t, s]), int(AL[t, s + 1]), int(AL[t + 1, s + 1]), int(AL[t + 1, s])) for t in range(nt) for s in range(nu)]
    # contour rentre de 0,02 : les faces s'arretent la, le chant porte les chanfreins
    B2 = [tuple(Q[j, :2]) for j in bord]; dedans = np.array(rentre(B2, .02)); dedans = dedans if aire(B2) > 0 else np.array(rentre(B2[::-1], .02))[::-1]
    flap = {GD[i][k] for i in range(ip + 1, nl) for k in range(2, NC)}; dr = lambda j, a: TAN * max(0.0, PLI - a) if j in flap else 0.0
    P = lambda j, u, a, v: pt(c, u, v - dr(j, a), a)
    W = Q.copy()
    for j, q in zip(bord, dedans): W[j, :2] = q
    V = [P(j, W[j, 0], W[j, 1], W[j, 2]) for j in range(ns)]
    ile = lambda a: int(np.searchsorted([51.35, 61.75, 71.85, 80.75], -a)); pl = [(W[j, 0], -W[j, 1]) for j in range(ns)]; piece = Piece()

    def nappe(F, V, fin, dec):
        UV = [[(pl[j][0] + 60 * ile(np.mean([W[t, 1] for t in f])), pl[j][1] + dec) for j in f] for f in F]; u_ = sorted({j for f in F for j in f}); n_ = {j: i for i, j in enumerate(u_)}; return [V[j] for j in u_], [[n_[j] for j in f] for f in F], UV, fin
    piece.ajoute(*nappe(F, V, BLANC, 0))
    # peau exterieure : memes bords, trois files suffisent au milieu
    f_ = lambda k, i: G[i][k] if k < 2 else GD[i][k]; Fe = []; cols = lambda i: list(range(3, NC)) if i in (0, nl - 1) else [3, 8, 14]
    for i in range(nl - 1):
        g0, g1 = [G[i][k] for k in (0, 1, 2)], [G[i + 1][k] for k in (0, 1, 2)]; d0, d1 = [GD[i][2]] + [GD[i][k] for k in cols(i)], [GD[i + 1][2]] + [GD[i + 1][k] for k in cols(i + 1)]
        g0, g1 = ([x for n, x in enumerate(g) if n != 1 or i_ in (0, nl - 1)] for g, i_ in ((g0, i), (g1, i + 1)))
        for A, B in ((g0, g1), (d0, d1)): Fe += [(A[0], A[1], B[1], B[0]) if len(A) == len(B) == 2 else t for t in ([0] if len(A) == len(B) == 2 else couture(A, B, plan))] if len(A) != len(B) or len(A) == 2 else [(A[n], A[n + 1], B[n + 1], B[n]) for n in range(len(A) - 1)]
    Ve = [P(j, W[j, 0], W[j, 1], 0.0) for j in range(ns)]; piece.ajoute(*nappe(Fe, Ve, NOIR, 200))
    # chant : chanfrein, peau noire, ame blanche, chanfrein
    m = len(bord); an = [[Ve[j] for j in bord], [P(j, *Q[j, :2], .02) for j in bord], [P(j, *Q[j, :2], PEAU) for j in bord], [P(j, *Q[j, :2], Q[j, 2] - .02) for j in bord], [V[j] for j in bord]]
    dz = [0, .028, .028 + PEAU - .02, .028 + LEVRE - .04, .056 + LEVRE - .04]; Fc, Uc, Mc = [], [], []; arc, dec = 0.0, 3000.0
    for i in range(m):
        j = (i + 1) % m; l = max(math.dist(an[1][i], an[1][j]), 1e-4)
        if arc > 9.5 or (l > 9 and arc > 0): arc = 0.0; dec += 40.0
        for r in range(4): Fc.append((r * m + i, r * m + j, (r + 1) * m + j, (r + 1) * m + i)); Uc.append([(dec + arc, dz[r]), (dec + arc + l, dz[r]), (dec + arc + l, dz[r + 1]), (dec + arc, dz[r + 1])]); Mc.append(NOIR if r < 2 else BLANC)
        arc += l
    piece.ajoute(np.vstack([np.array(q) for q in an]), Fc, Uc, Mc)
    return lisse(piece.T(ouvre(c)), 40)


# ------------------------------------------------------------------ quincaillerie
def pose(p, c, a, ordre="UDV", at=(0, 0, 0), ouverte=True):
    """Place une piece decrite dans le repere de charniere a l'abscisse a ; ouverte : elle suit la porte, sinon elle reste fixe."""
    M = cadre(c, a, ordre) @ tra(*at); return p.T(ouvre(c) @ M if ouverte else M)


def rouleau(profil, n, fin, **k): return revolution(profil, n, fin, **k)


def vis(r=.125, h=.07, n=10, fin="cadmium_jaune"):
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


H_NOEUD = (.28, .30, .30)                                                     # demi-noeuds des bouts, par charniere
R_NOEUD = (.17, .18, .18)


def lames(c):
    """Lames de charniere solidaires de la porte : crochets noirs et lame claire a l'avant, lames encastrees au milieu et a l'arriere."""
    P = []; A = lambda p, a, ordre="UDV", at=(0, 0, 0): P.append(pose(p, c, a, ordre, at))
    # avant : la peau noire s'evase et enveloppe le noeud ; lame claire tangente au noeud, chant avant noir en pointe, trois boulons dores [P]
    r = R_NOEUD[0]; bas = [(.62, .03), (.62, -.006), (.46, -.034), (.30, -.086), (.15, -.146)] + cercle(0, 0, r, 9, 270, 90)[:-1] if False else [(.62, .03), (.62, -.006), (.46, -.034), (.30, -.086), (.15, -.146)] + [(r * math.cos(math.radians(t)), r * math.sin(math.radians(t))) for t in range(270, 89, -20)]
    for i, (b0, b1) in enumerate(partage(3.12, H_NOEUD[0])[0]):
        A(peint(extrusion(bas + [(.26, .163), (.26, .03)], -min(b1, 3.09), -max(b0, .03), fin="noir_brillant", fin_cote=NOIR), lambda x, y, z: y > .155 and x > .05, BLANC), A0, "UVD")
    A(peint(bloc(adouci([(.20, -.045), (.50, -.045), (1.0, -.14), (1.03, -.42), (1.03, -3.06), (.20, -3.06)], [0, .1, .06, .1, .10, 0], 45), .10, .172, c=.018, fin=BLANC), lambda x, y, z: y > -.10 and z < .168, "noir_brillant"), A0)
    for b in (.50, 1.58, 2.66):
        A(revolution([(-.02, 0), (-.02, .155), (.022, .155), (.022, .102), (.15, .102), (.17, .085), (.17, .055), (.10, .045), (.10, 0)], 12, "cadmium_jaune", fins=[BLANC] * 3 + ["cadmium_jaune"] * 5), A0, at=(.55, -b, .172))
    for u in (1.055, 1.082): A(balaye(np.array([(u, .146, -.72), (u - .004, .147, -1.8), (u - .006, .146, -2.95)]), .013, 5, "mastic_creme"), A0, "UVD")          # deux filets de mastic paralleles, sous la lame [P]
    # milieu et arriere : lame affleurante dehors, plaque debordante dedans
    for k in (1, 2):
        a, l = CH[k][0], CH[k][0] - CH[k][1]
        for b0, b1 in partage(l, H_NOEUD[k])[0]:
            r = R_NOEUD[k]; q = [(.30, .02), (.30, .145)] + cercle(0, 0, r, 13, math.degrees(math.asin(.145 / r)), 360 + math.degrees(math.asin(.02 / r))); A(peint(extrusion(q, -b1, -b0, fin=BLANC), lambda x, y, z: y < .03 or x < -.06, NOIR), a, "UVD")
        A(peint(extrusion([(.26, .005), (.79, .005), (.955, -.16), (.955, .16 - l), (.79, -l - .005), (.26, -l - .005)], .012, .15, fin=BLANC), lambda x, y, z: z < .14, NOIR), a)
        A(bloc([(.24, .05), (.86, .05), (1.05, -.14), (1.05, .14 - l), (.86, -l - .05), (.24, -l - .05)] if k == 1 else adouci([(.24, .05), (1.05, .05), (1.05, -l - .05), (.24, -l - .05)], [0, .26, .26, 0]), .128, .182, c=.018, fin=BLANC), a)
        for b in (.42, l / 2, l - .42):
            if k == 1: A(vis(.15, .06, 10, "acier_phosphate"), a, at=(.66, -b, .182))
            else: A(mastic(.21, .07) + boulon(.31, .15, .085, .07, "acier_phosphate"), a, at=(.66, -b, .182))
            A(revolution([(.02, 0), (.02, .16), (-.002, .15), (-.002, .062), (.008, .05), (.008, 0)], 10, NOIR), a, at=(.66, -b, 0))                      # tetes fraisees, a fleur dehors [C]
    return somme(P)


def fixes(c):
    """Lames fixes boulonnees sur le bord du puits, leurs trois noeuds et les axes brillants qui depassent."""
    P = []; A = lambda p, a, ordre="DVU", at=(0, 0, 0): P.append(pose(p, c, a, ordre, at, False))
    for k, (a, a1) in enumerate(CH):
        l = a - a1; r = R_NOEUD[k]; ht = (.95, 1.05 if c > 0 else .78, 1.10)[k]; vt = .42 if k == 2 else .27
        for b0, b1 in partage(l, H_NOEUD[k])[1]:
            t0, t1 = math.degrees(math.acos(-.035 / r)), 360 + math.degrees(math.acos(.022 / r)); A(peint(extrusion([(-.035, vt)] + cercle(0, 0, r, 14, t0, t1) + [(.022, vt)], -b1, -b0, fin=BLANC), lambda x, y, z: x + y < .06, NOIR), a, "UVD")
        if k == 0: q = [(-.34, .205), (-.34, ht - .15), (-.49, ht), (-2.63, ht), (-2.78, ht - .15), (-2.78, .205)]
        elif k == 1: q = [(0, .205), (0, ht - .18), (-.18, ht), (.18 - l, ht), (-l, ht - .18), (-l, .205)]
        else: q = adouci([(.20, .215), (.20, ht), (-3.60, ht), (-3.60, .215)], [.43] * 4)
        A(bloc(q, -.04, .03, c=.018, fin=BLANC), a); A(extrusion(rentre(q, -.045), -.115, -.03, fin="mastic_noir"), a)
        for x in ((-.62, -2.50), (-.42, .42 - l), (-.24, -3.16))[k]:
            if k == 2: A(mastic(.34, .10, 12) + boulon(.46, .22, .13, .12, "acier_phosphate"), a, at=(x, .66, .03))
            else: A(vis(.15, .07, 10, "cadmium_jaune" if k == 0 else "acier_phosphate"), a, at=(x, .62 if ht > .9 else .50, .03))
        z0, z1 = (-.002, -l - .02) if k == 0 else (.13, -l - .16); A(revolution([(z1, 0), (z1, .085), (z1 + .035, .12), (z0 - .035, .12), (z0, .085), (z0, 0)], 12, "acier_poli"), a, "UVD")
    return somme(P)


# ------------------------------------------------------------------ lattes vissees et joints
LATTES = [(-48.13, -62.65), (-66.72, -73.90), (-74.10, -81.27)]                # la latte est coupee devant chaque charniere, et une fois au milieu de son troncon arriere [V]
VIS_LATTE = [[A0 - b for b in (3.53, 4.94, 6.36, 7.80, 9.30, 10.82, 12.35, 14.01, 15.46, 16.90)], list(np.linspace(-67.15, -73.45, 6)), list(np.linspace(-74.55, -80.80, 6))]


def le_long(c, a): return (a - A0) / axe(c, A0)[1][2]


def latte(c):
    """Lattes en L vissees sur le bord interieur : ame plate contre la porte, aile debout cote charniere, coins ronds."""
    P = []; S_ = lambda um, vm, z: [(x, y, z) for x, y in ((.165, .15), (um, .15), (um, .205), (um - .02, .225), (.285, .225), (.250, .235), (.232, .262), (.225, .30), (.225, vm - .015), (.21, vm), (.18, vm), (.165, vm - .015))]
    for i, (a0, a1) in enumerate(LATTES):
        z0, z1 = le_long(c, a0), le_long(c, a1); av = [(.80, .40, 0)] if i == 2 else [(.60, .33, 0), (.72, .38, .05), (.80, .40, .16)]; ar = [(.80, .40, .16), (.72, .38, .05), (.60, .33, 0)]
        n = max(1, math.ceil((z0 - z1) / 9.0)); mi = [(.80, .40, None, z0 + (z1 - z0) * t / n) for t in range(1, n)]
        P.append(pose(voile([S_(u, v, z0 - e) for u, v, e in av] + [S_(u, v, z) for u, v, _, z in mi] + [S_(u, v, z1 + e) for u, v, e in ar], BLANC), c, A0, "UVD"))
        for a in VIS_LATTE[i]: P.append(pose(vis(), c, a, at=(.52, 0, .225)))
    return somme(P)


def joint(c):
    """Joint tubulaire rouge le long de la charniere, ouvert a l'avant, avec sa semelle pincee sous la latte."""
    P = []; n = 12; R_ = lambda r, z: [(.045 + r * math.cos(2 * math.pi * i / n), .262 + r * math.sin(2 * math.pi * i / n), z) for i in range(n)]
    for a0, a1 in ((-48.10, -62.68), (-66.69, -81.29)):
        z0, z1 = le_long(c, a0), le_long(c, a1); q = voile([R_(.082, z0 - .55), R_(.082, z0)] + [R_(.13, z0 + (z1 - z0) * t / 2) for t in range(3)], ROUGE)
        P.append(pose(peint(q, lambda x, y, z: z > z0 - .56 and math.hypot(x - .045, y - .262) < .10 and z < z0 - .05, "caoutchouc_noir"), c, A0, "UVD"))
    for i, (a0, a1) in enumerate(LATTES):
        z0, z1 = le_long(c, a0) + .04, le_long(c, a1) - .04; S_ = lambda um, z: [(.08, .12, z), (um, .12, z), (um, .165, z), (.08, .165, z)]
        P.append(pose(voile([S_(.70, z0), S_(.82, z0 - .07), S_(.86, z0 - .18), S_(.86, (z0 + z1) / 2), S_(.86, z1 + .18), S_(.82, z1 + .07), S_(.70, z1)], ROUGE, dec=300), c, A0, "UVD"))
    return somme(P)


def poutre(c):
    """Corniere fixe qui raidit le bord du puits et porte les lames fixes ; plus basse et sans aile la ou passe la bielle de direction."""
    P = []; H_ = [(-.22, .32), (-.10, .32), (-.10, 1.12), (.28, 1.12), (.30, 1.14), (.30, 1.18), (.28, 1.20), (-.20, 1.20), (-.22, 1.18)]; B_ = [(-.22, .32), (-.10, .32), (-.10, .78), (-.12, .80), (-.20, .80), (-.22, .78)]
    for a0, a1, S_ in ((-45.35, -62.55, H_), (-62.57, -70.95, B_), (-70.97, -91.5, H_)):
        z0, z1 = le_long(c, a0), le_long(c, a1); n = max(1, math.ceil((z0 - z1) / 9.5)); P.append(pose(voile([[(x, y, z0 + (z1 - z0) * t / n) for x, y in S_] for t in range(n + 1)], BLANC), c, A0, "UVD", ouverte=False))
    return somme(P)


def equerre(c):
    """Petite equerre blanche fixe dans le coin avant du puits, avec ses rivets, son boulon transversal et la douille doree pendante [P]."""
    P = []; A = lambda p, ordre="UVD", at=(0, 0, 0): P.append(pose(p, c, A0, ordre, at, False))
    A(bloc(adouci([(-.05, .225), (.55, .225), (.76, .48), (.76, 1.55), (-.05, 1.55)], [.04, .10, .10, .12, .04], 45), -3.00, -2.90, c=.02, fin=BLANC)); A(bloc(adouci([(-2.95, .46), (-3.62, .56), (-3.62, 1.20), (-2.95, 1.32)], [0, .12, .12, 0], 45), .69, .77, c=.02, fin=BLANC), "DVU")
    for u, v in ((.12, 1.30), (.36, 1.20), (.58, 1.08)): A(vis(.075, .045, 8, "cadmium_jaune"), at=(u, v, -2.90))
    A(boulon(.31, .17, .085, .15, "cadmium_jaune", .19, "visserie"), "DVU", (-3.32, .84, .77)); A(boulon(.31, .14, 0, 0, "cadmium_jaune"), "VDU", (.84, -3.32, .67)) if False else None
    A(bloc(adouci([(.24, -2.92), (.24, -2.36), (.62, -2.36), (.62, -2.92)], [0, .10, .10, 0], 45), 1.20, 1.27, c=.015, fin=BLANC), "UDV")
    A(revolution([(.70, 0), (.70, .07), (.73, .10), (.92, .10), (.92, .135), (.98, .135), (.98, .105), (1.16, .105), (1.16, .16), (1.21, .16), (1.21, 0)], 12, "cadmium_jaune"), "UDV", (.43, -2.62, 0))
    return somme(P)


def pieces():
    R = []
    for c, n in COTES:
        cote = "gauche" if c > 0 else "droite"
        R.append(dict(p=porte(c), nom="TRAPPE_PORTE_" + n, os_="PORTE_" + n, atlas="S", densite=1.0, eclate=(7 * c, -5, 0), niv=5, ref="[P] [V]", libelle="Trappe %s : panneau composite, peau noire dehors, plateau blanc dedans, bout arrière plié vers l'extérieur" % cote))
        R.append(dict(p=lames(c), nom="TRAPPE_LAMES_" + n, os_="PORTE_" + n, atlas="S", densite=1.0, eclate=(5 * c, -1, 0), niv=4, ref="[P] [C]", libelle="Lames de charnière de la trappe %s : crochets noirs à l'avant, lames boulonnées au milieu et à l'arrière" % cote))
        R.append(dict(p=fixes(c), nom="TRAPPE_CHARNIERES_" + n, os_="FIXE", atlas="S", densite=1.0, eclate=(4 * c, 2, 0), niv=3, ref="[C] [V]", libelle="Trois charnières %s : lames fixes, nœuds et axes" % ("gauches" if c > 0 else "droites")))
        R.append(dict(p=latte(c), nom="TRAPPE_LATTE_" + n, os_="PORTE_" + n, atlas="S", densite=1.0, eclate=(3 * c, -2, 0), niv=4, ref="[P] [V]", libelle="Lattes vissées de la trappe %s, elles pincent le joint" % cote))
        R.append(dict(p=joint(c), nom="TRAPPE_JOINT_" + n, os_="PORTE_" + n, atlas="S", densite=.7, eclate=(4 * c, -1.5, 0), niv=4, ref="[P] [V]", libelle="Joint tubulaire rouge de la trappe %s" % cote))
        R.append(dict(p=poutre(c), nom="TRAPPE_POUTRE_" + n, os_="FIXE", atlas="S", densite=.7, eclate=(6 * c, 3, 0), niv=1, ref="[E]", libelle="Cornière fixe du bord %s du puits" % cote))
        R.append(dict(p=equerre(c), nom="TRAPPE_EQUERRE_" + n, os_="FIXE", atlas="S", densite=1.0, eclate=(3 * c, 3, 3), niv=2, ref="[P]", libelle="Équerre avant %s, avec son boulon et sa douille dorés" % cote))
    return R
