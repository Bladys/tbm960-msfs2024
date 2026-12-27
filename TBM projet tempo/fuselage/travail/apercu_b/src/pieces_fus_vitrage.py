# -*- coding: utf-8 -*-
"""Module `vitrage` : pare-brise, glace laterale droite, glace de la porte pilote, sept hublots, issue de secours.
Repere H = (x, y, a) en pouces ; carte (u, a) : developpement de la peau vu de dehors ; e = ecart hors du contour d'une ouverture, d = hauteur hors de la peau.
Tout se deduit de F.contour(...) : si les contours communs sont corriges, le module suit.
Mesures : photos redressees dans la carte de chaque ouverture (N330KT, F-HAHF, N961PG calees ; TBM 960 et 980 de face, calees par moi). Vis du cadre au pas de 50 mm (1,97 in)."""
import math
import numpy as np
from geo import *
import formes as X
import tolerie as T
import surface_fuselage as S
import cotes_fuselage as F

J = F.JEU; G_, D_ = 1, -1
K0 = T.Carte(0)                                   # carte du toit et du pare-brise : u vers la droite de l'avion (u = -x pres de l'axe)
PAS = 1.97                                        # 50 mm
DECORS = []
CREME, NOIR, GRIS = "garniture_claire", "garniture_noire", "garniture_grise"


# ================================================================== outils
def leger(K, C, tol=.014, lmax=2.6, ferme=True):
    """contour allege : le moins de points possible pour que la corde s'ecarte de moins de tol de la peau, segments de lmax au plus. Garde les coins vifs."""
    C = T.serre(T.propre(T.direct(C)), .35, .35) if ferme else T.serre(np.asarray(C, float), .35, .35, False)
    if ferme:
        e0, e1 = C - np.roll(C, 1, 0), np.roll(C, -1, 0) - C; an = np.abs(np.arctan2(e0[:, 0] * e1[:, 1] - e0[:, 1] * e1[:, 0], (e0 * e1).sum(1))); C = np.roll(C, -int(an.argmax()), 0); D = np.r_[C, C[:1]]
    else:
        D = C
    P = K.point(D); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; I = [0]; n = len(D) - 1
    while I[-1] < n:
        i = I[-1]; j = i + 1
        while j < n and L[j + 1] - L[i] <= lmax:
            w = P[j + 1] - P[i]; l = np.linalg.norm(w); m = P[i + 1:j + 1] - P[i]
            if np.linalg.norm(np.cross(m, w), axis=1).max() / max(l, 1e-9) > tol: break
            j += 1
        I.append(j)
    return D[I[:-1]] if ferme else D[I]


def anneau(K, C, prof, fins="joint_noir", ferme=True, bouts=True):
    """Solide de section fermee prof = [(e, d), ...] le long du contour C de la carte K (une seule evaluation de la surface). prof peut varier : tableau (points, m, 2).
    fins : une finition, une liste par segment de profil, ou une fonction (i, q) -> finition."""
    C = np.asarray(C, float); k = len(C); pr = np.asarray(prof, float); pr = np.broadcast_to(pr, (k,) + pr.shape) if pr.ndim == 2 else pr; m = pr.shape[1]; W = T._dehors(C, ferme)
    V = K.point((C[:, None] + pr[..., :1] * W[:, None]).reshape(-1, 2), pr[..., 1].ravel()); L = T.longueur(C, ferme); pp = np.r_[pr[0], pr[0][:1]]; H = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pp, axis=0), axis=1))]
    s = .5 * float((pp[:-1, 0] * pp[1:, 1] - pp[1:, 0] * pp[:-1, 1]).sum()); fi = fins if callable(fins) else (lambda i, q: fins) if isinstance(fins, str) else (lambda i, q: fins[q]); Q, U, M = [], [], []
    for i in range(k if ferme else k - 1):
        j = (i + 1) % k; b = math.floor(L[i] / 90.0) * 500.0
        for q in range(m):
            r = (q + 1) % m; f = (i * m + q, j * m + q, j * m + r, i * m + r); u = [(b + L[i], H[q]), (b + L[i + 1], H[q]), (b + L[i + 1], H[q + 1]), (b + L[i], H[q + 1])]
            if s > 0: f, u = f[::-1], u[::-1]
            Q.append(f); U.append(u); M.append(fi(i, q))
    if not ferme and bouts:
        for i, sg in ((0, 1), (k - 1, -1)):
            f = [i * m + q for q in range(m)]; u = [(9000 + sg * 40 + x, y) for x, y in pr[i]]; f, u = (f, u) if (sg > 0) == (s > 0) else (f[::-1], u[::-1]); Q.append(tuple(f)); U.append(u); M.append(fi(min(i, k - 2), 0))
    return Piece().ajoute(V, Q, U, M)


def lames(nom, L):
    """Objet verre : L = [(K, C, d0, d1, maille, finition), ...] ; deux faces a normales exactes et une ceinture chacune. La premiere lame est dessinee d'abord (la plus a l'interieur)."""
    VV, FF, NN, UU, MM = [], [], [], [], []; o = 0
    for z, (K, C, d0, d1, maille, fin) in enumerate(L):
        P, Tr, bo, _ = T.triangule(C, (), maille); A, N = K.point(P), K.normale(P); b = np.array(bo[0]); n, k = len(P), len(b); r = Tr[:, ::-1]; VV += [A + d1 * N, A + d0 * N]
        FF += [tuple(t) for t in (Tr + o).tolist()] + [tuple(t) for t in (r + o + n).tolist()]; NN += [N[Tr].reshape(-1, 3), -N[r].reshape(-1, 3)]; UU += [P[Tr].reshape(-1, 2) + [z * 300, 0], (P[r] * [-1, 1]).reshape(-1, 2) + [2000 + z * 300, 0]]
        t = A[np.roll(b, -1)] - A[np.roll(b, 1)]; X_ = np.cross(t, N[b]); X_ /= np.linalg.norm(X_, axis=1, keepdims=True); s = T.longueur(P[b]); q, qn, qu = [], [], []
        for i in range(k):
            l = (i + 1) % k; q.append((int(b[i]) + o, int(b[i]) + o + n, int(b[l]) + o + n, int(b[l]) + o)); qn += [X_[i], X_[i], X_[l], X_[l]]; f = 4000 + z * 300 + math.floor(s[i] / 90) * 500; qu += [(f + s[i], d1), (f + s[i], d0), (f + s[i + 1], d0), (f + s[i + 1], d1)]
        FF += q; NN.append(np.array(qn)); UU.append(np.array(qu)); MM += [fin] * (2 * len(Tr) + k); o += 2 * n
    return T._objet(nom, np.concatenate(VV), FF, np.concatenate(NN), np.concatenate(UU), MM)


def plaque(K, C, d0, d1, b=.04, fin="plastique_noir", dessous=True):
    """petite plaque epousant la peau : contour C, faces a d1 (cote peau) et d0 (cote cabine), aretes cassees de b sur la face d0 (et sur d1 si dessous=False)."""
    C = T.propre(T.direct(C)); n = len(C); I = T.decale(C, -b); V = np.concatenate([K.point(I, d0), K.point(C, d0 + b), K.point(C, d1 - (0 if dessous else b)), K.point(C if dessous else I, d1)]); m = 3 if dessous else 4; V = V[:m * n]; L = T.longueur(C); Q, U = [], []
    Q.append(tuple(range(n))[::-1]); U.append([(-x, y) for x, y in I[::-1]]); Q.append(tuple((m - 1) * n + i for i in range(n))); U.append([(x + 60, y) for x, y in (C if dessous else I)])
    for i in range(n):
        j = (i + 1) % n
        for q in range(m - 1): Q.append((q * n + i, q * n + j, (q + 1) * n + j, (q + 1) * n + i)); U.append([(200 + L[i], q * .5), (200 + L[i + 1], q * .5), (200 + L[i + 1], q * .5 + .5), (200 + L[i], q * .5 + .5)])
    return Piece().ajoute(V, Q, U, fin)


def rect_ua(u0, u1, a0, a1, r=.2):
    """rectangle a coins arrondis dans la carte"""
    return T.arrondi([(u0, a0), (u1, a0), (u1, a1), (u0, a1)], r, max(.08, r * .45))


def vis(d=.31, h=.011, n=10, fin="vis_peinte"):
    """Tete fraisee peinte, affleurante, empreinte cruciforme : 26 triangles. Le bord plonge sous la peau, l'empreinte reste au-dessus (la peau n'est pas percee sous les vis)."""
    r = d / 2; A = 2 * math.pi * (np.arange(n) + .5) / n; E = [(r * math.cos(t), r * math.sin(t), -.008) for t in A]; B = math.pi / 4 * np.arange(8); R = np.where(np.arange(8) % 2 == 0, .62 * r, .20 * r); E += [(q * math.cos(t), q * math.sin(t), h) for t, q in zip(B, R)] + [(0, 0, h - .009)]; Q = []; i = j = 0
    while i < n or j < 8:                         # couronne entre le bord (n points) et l'etoile (8 points)
        ta = A[i] if i < n else 9e9; tb = B[j] + 1e-3 if j < 8 else 9e9
        if ta < tb: Q.append(((i - 1) % n, i % n, n + (j - 1) % 8)); i += 1
        else: Q.append((n + (j - 1) % 8, (i - 1) % n, n + j % 8)); j += 1
    m = len(Q); Q += [(n + k, n + (k + 1) % 8, n + 8) for k in range(8)]; return Piece().ajoute(E, Q, [[E[p][:2] for p in f] for f in Q], [fin] * m + ["fond_vis"] * 8)


def seme(K, P, d=.31, h=.011, tourne=None):
    """vis aux points (u, a) de la carte K ; empreintes tournees au hasard, toujours pareil"""
    P = np.asarray(P, float).reshape(-1, 2); g = np.random.RandomState(960 + len(P)).uniform(0, 90, len(P)) if tourne is None else np.full(len(P), tourne); v = vis(d, h); return somme([v.T(M @ rot("Z", a)) for M, a in zip(T.reperes(K, P, 0.0), g)])


def reg(s0, s1, pas=PAS):
    """abscisses regulieres de s0 a s1, pas le plus proche du pas demande"""
    return np.linspace(s0, s1, max(1, round(abs(s1 - s0) / pas)) + 1)


# ================================================================== pare-brise
def _pb():
    """contours utiles du pare-brise : cote gauche dans K0 (u = -x), du coin bas interieur au coin haut interieur, et demi-largeur du montant"""
    K, C = F.contour("pare_brise_g"); D = T.serre(C, .25, .25); P = K.point(D); ib = int((P[:, 2] - 2 * P[:, 0]).argmax()); ih = int((-P[:, 2] - 2 * P[:, 0]).argmax()); Q = np.roll(D, -ib, 0); R = np.roll(P, -ib, 0); n = (ih - ib) % len(D)
    A = (Q[:n + 1], R[:n + 1]) if R[:n + 1, 0].max() > 10 else (np.r_[Q[n:], Q[:1]][::-1], np.r_[R[n:], R[:1]][::-1])      # bord bas, coin, bord arriere, bord haut
    return K, C, K0.de_points(A[1]), A[1], P[ib], P[ih]


def couture():
    """couture basse du cadre dans K0, de l'extremite droite (V) a l'extremite gauche ; abscisse 0 au milieu"""
    t = np.linspace(-1.2915, 1.2915, 181); C = K0.de_theta(np.stack([t, S.a_couture(t)], 1)); L = T.longueur(C, False); return C, L - L[-1] / 2


ARC_HAUT = [(0, -125.45), (3, -125.5), (6, -125.8), (9, -126.45), (12, -127.55), (14, -128.6), (16, -130.0), (17.7, -131.5)]      # joint du haut du cadre (|x|, a) : releve sur les vues de face du 960 et du 980 et sur N330KT [M]


def arc_haut():
    P = np.array(ARC_HAUT, float); P = np.r_[P[:0:-1] * [-1, 1], P]; x = np.linspace(-17.7, 17.7, 73); a = np.array([S.pchip(np.array([q[0] for q in ARC_HAUT]), np.array([q[1] for q in ARC_HAUT]))(abs(v)) for v in x], float).ravel(); C = K0.dessus(np.stack([x, a], 1)); L = T.longueur(C, False); return C, L - L[-1] / 2


def sur(C, L, s):
    """points d'une ligne ouverte aux abscisses s (L : abscisses de ses points)"""
    return np.stack([np.interp(s, L, C[:, i]) for i in (0, 1)], 1)


JOINT_PB = [(.30, -.066), (.02, -.008), (-.15, -.010), (-.11, -.12)]                                          # joint noir du pare-brise : le noir ne descend pas dans l'epaisseur, le liseré creme commence aussitot [P]
JOINT_LAT = [(.30, -.066), (.02, -.008), (-.15, -.010), (-.15, -.47)]                                         # glaces laterales et hublots : tranche noire de toute l'epaisseur du verre [P]
CADRE_PB = [(-.08, -.135), (-.14, -1.25), (-.02, -1.42), (.78, -2.50), (1.06, -2.74), (1.15, -2.69), (1.15, -2.61), (.42, -2.45), (.30, -.135)]
CADRE_LAT = [(-.13, -.49), (-.24, -.60), (-.26, -1.15), (-.10, -1.35), (.80, -2.55), (1.06, -2.74), (1.15, -2.69), (1.15, -2.61), (.42, -2.50), (.30, -.49)]


def pare_brise(L):
    K, C, U, P, Cb, Ch = _pb(); ab, ah = Cb[2], Ch[2]; wi = lambda a: np.interp(a, [ah, ab], [Ch[0], Cb[0]])     # demi-largeur entre les deux verres
    for nom, cote, lib in (("pare_brise_g", "G", "gauche, devant le pilote"), ("pare_brise_d", "D", "droit")):
        k, c = F.contour(nom, -.12); o = lames("VITRE_PB_" + cote, [(k, leger(k, c, .016, 3.0), -.47, -.02, (2.2, 3.0), "vitre")]); L.append(dict(p=o, nom="VITRE_PB_" + cote, os_="FUSELAGE", libelle="Pare-brise " + lib + " : glace galbée chauffante, qui suit la forme du nez", ref="[M] [R]", eclate=(14 if cote == "G" else -14, 14, 16), atlas="V"))
    j = Piece()
    for nom in ("pare_brise_g", "pare_brise_d"): k, c = F.contour(nom); j = j + anneau(k, leger(k, c, .010, 2.4), JOINT_PB, "joint_noir")
    L.append(dict(p=j, nom="VITRE_PB_JOINT", os_="FUSELAGE", libelle="Joint noir des deux glaces du pare-brise, affleurant entre le verre et le cadre", ref="[M] [P]", eclate=(0, 8, 9), atlas="A"))
    # couvre-joint du montant central : bande plate rapportee, vissee par deux rangees
    a0, a1 = ab - .42, ah - .22; wb = lambda a: wi(a) - .02; z = np.linspace(a0, a1, 5)[1:-1]; q = [(wb(a0) - .1, a0), (wb(a0), a0 - .1)] + [(wb(v), v) for v in z] + [(wb(a1), a1 + .1), (wb(a1) - .1, a1)]; q = np.array(q); q = np.r_[q * [-1, 1], q[::-1]]; q = K0.dessus(np.stack([-q[:, 0], q[:, 1]], 1))
    L.append(dict(p=T.tole("VITRE_PB_COUVRE_JOINT", K0, q, d0=-.02, d1=.045, maille=(1.5, 3.0), biseau=.03, bord=(1.6, 2.4)), nom="VITRE_PB_COUVRE_JOINT", os_="FUSELAGE", libelle="Couvre-joint central : bande plate vissée sur le montant, entre les deux glaces", ref="[M] sur deux photos de face", eclate=(0, 14, 13), atlas="A"))
    # filet de mastic de la couture basse et des deux bouts du montant
    CC, LL = couture(); m = anneau(K0, leger(K0, CC, .010, 1.8, False), [(-.13, -.022), (-.07, .014), (.07, .014), (.13, -.022)], "mastic_creme", ferme=False)
    for av, w in ((a0 + .13, wi(a0) - .06), (a1 - .15, wi(a1) - .06)): m = m + anneau(K0, K0.dessus([(-w, av), (0, av), (w, av)]), [(-.13, -.022), (-.08, .010), (.08, .010), (.13, -.022)], "mastic_creme", ferme=False)
    L.append(dict(p=m, nom="VITRE_PB_MASTIC", os_="FUSELAGE", libelle="Filet de mastic le long de la couture entre le nez et le cadre du pare-brise, et aux deux bouts du montant", ref="[P] [M]", eclate=(0, 6, 8), atlas="A"))
    # vis du cadre
    s = .985 + PAS * np.arange(17); s = np.r_[-s[::-1], s]; R1 = T.decale(CC, 1.0, False); e = .5 if (R1[len(R1) // 2] - CC[len(CC) // 2])[1] < 0 else -.5; v = seme(K0, sur(T.decale(CC, e, False), LL, s), .31)
    CA, LA = arc_haut(); s = .985 + PAS * np.arange(9); s = np.r_[-s[::-1], s]; v = v + seme(K0, sur(CA + [0, .62], LA, s), .24, .009)                               # rangee exterieure du haut, pres du joint
    a = reg(ab - 1.9, ah + 1.0, 1.9)
    for c in (1, -1): v = v + seme(K0, K0.dessus(np.stack([c * (wi(a) - .43), a], 1)), .22, .056)      # sur le couvre-joint (epais de .045)
    coin = np.array([(22.9, 15.18, -101.4), (23.9, 14.35, -102.5), (24.8, 13.2, -103.9), (25.3, 12.15, -105.0), (25.45, 12.48, -106.3), (25.44, 13.63, -107.9), (25.22, 14.72, -109.5), (24.84, 15.79, -111.0), (24.33, 16.99, -112.6), (23.88, 18.06, -114.5)]); LU = T.longueur(U, False); i0 = int(np.linalg.norm(P - coin[-1], axis=1).argmin()); W = T._dehors(U, False); W = W if ((U + W * .5)[len(U) // 2] @ [-1, 0]) > (U[len(U) // 2] @ [-1, 0]) else -W
    i1 = int(np.abs(P[len(P) // 2:, 0] - (Ch[0] + .75)).argmin()) + len(P) // 2; s = reg(LU[i0], LU[i1])[1:]; H = sur(U + .5 * W, LU, s)                                 # rangee interieure, a .5 in du verre : bord arriere puis bord haut
    g3 = np.array([(25.77, 11.34, -107.5), (25.70, 12.62, -109.8), (25.45, 13.88, -111.7), (25.01, 15.36, -112.9), (24.67, 16.33, -114.0)])
    for c in (1, -1): v = v + seme(K0, np.r_[K0.de_points(coin * [c, 1, 1]), H * [c, 1]], .24, .009)
    kp, cp = F.contour("pilote", .5); cp = T.serre(cp, .3, .3); Pp = kp.point(cp); Lp = T.longueur(cp); i = int(np.linalg.norm(Pp - g3[-1], axis=1).argmin()); sg = 1 if Pp[(i + 20) % len(cp), 1] > Pp[i, 1] else -1; g = T.au_long(cp, Lp[i] + sg * PAS * np.arange(1, 14)); v = v + seme(kp, np.r_[kp.de_points(g3), g], .24, .009)      # rangee exterieure gauche, le long de la porte pilote
    L.append(dict(p=v, nom="VITRE_PB_VIS", os_="FUSELAGE", libelle="Vis à tête fraisée du cadre de pare-brise, peintes, au pas de 50 mm", ref="[M] rangées relevées sur N330KT, F-HAHF, N961PG et sur les vues de face", eclate=(0, 16, 18), atlas="A", niv=1, ouvert=1))
    # encadrement interieur, d'une seule piece autour des deux glaces
    B = np.r_[U, U[::-1] * [-1, 1]]; B = leger(K0, B, .02, 3.0); PB = K0.point(B); W = T._dehors(B); haut = (W[:, 1] < -.55) & (PB[:, 2] < -118); bas = PB[:, 2] > -107.6; nb = len(B)
    def fin(i, q):
        j_ = (i + 1) % nb
        if bas[i] and bas[j_]: return NOIR
        return GRIS if (haut[i] and haut[j_] and 2 <= q <= 5) else CREME
    L.append(dict(p=anneau(K0, B, CADRE_PB, fin), nom="VITRE_PB_CADRE_INT", os_="FUSELAGE", libelle="Encadrement intérieur du pare-brise : habillage clair sur les côtés, sombre contre la casquette et sous le bandeau du haut", ref="[P] profondeur [E]", eclate=(0, -9, -14), atlas="C", densite=.7))
    n = 9; a = np.linspace(ab + .22, ah - .22, n); w = wi(a); Dp = np.interp(a, [ah, ab], [2.35, 1.55]); pr = np.stack([np.stack([x, y], 1) for x, y in ((w + .08, 0 * w - .135), (w + .13, -.45 * Dp - .1), (w + .02, -.86 * Dp), (w - .25, -Dp), (-w + .25, -Dp), (-w - .02, -.86 * Dp), (-w - .13, -.45 * Dp - .1), (-w - .08, 0 * w - .135))], 1)
    L.append(dict(p=anneau(K0, np.stack([0 * a, a], 1), pr, CREME, ferme=False), nom="VITRE_PB_MONTANT_INT", os_="FUSELAGE", libelle="Habillage intérieur du montant central", ref="[P] profondeur déduite des vues de face", eclate=(0, -7, -10), atlas="C"))
    L.append(dict(p=degivrage(K, C, U, W, LU, P, ab, ah, Cb[0], Ch[0]), nom="VITRE_PB_DEGIVRAGE", os_="FUSELAGE", libelle="Dégivrage électrique du pare-brise : borniers, barres d'alimentation claires et fils", ref="[M] sur les vues de face", eclate=(0, 4, 4), atlas="C"))


def degivrage(K, C, U, W, LU, P, ab, ah, xb, xh):
    """borniers pales pres du montant, barre claire au bord bas jusqu'a |x| = 14,6, barre au bord haut jusqu'a |x| = 12,4 avec son connecteur, fils vers la casquette [M]"""
    p = Piece(); W = T._dehors(U, False); W = W if ((U + W * .5)[len(U) // 2] @ [-1, 0]) > (U[len(U) // 2] @ [-1, 0]) else -W; mi = len(P) // 2; ibas = lambda x: int(np.abs(P[:mi, 0] - x).argmin()); ihau = lambda x: int(np.abs(P[mi:, 0] - x).argmin()) + mi
    x0, x1 = xb + .24, xb + 3.42; bo = K0.dessus(X.rect(x1 - x0, 2.25, .28, (x0 + x1) / 2, ab - 1.42)); barre = [(-.24, -.50), (.24, -.50), (.21, -.555), (-.21, -.555)]; barh = [(-.30, -.50), (.30, -.50), (.27, -.60), (-.27, -.60)]
    for c in (1, -1):
        m = np.array([c, 1]); p = p + plaque(K0, bo * m, -.86, -.50, .06, "plastique_blanc")
        B = (U - .56 * W)[ibas(x1 - .1):ibas(14.65)]; p = p + anneau(K0, leger(K0, B * m, .02, 3.0, False), barre, "plastique_blanc", ferme=False)
        H = (U - .52 * W)[ihau(12.4):ihau(xh + .35)]; p = p + anneau(K0, leger(K0, H * m, .02, 3.0, False), barh, "plastique_blanc", ferme=False)
        q = (U - .52 * W)[ihau(12.9)]; w = W[ihau(12.9)]; t = np.array([w[1], -w[0]]); r = np.array([q + t * x + w * y for x, y in X.rect(1.25, .62, .1)]); p = p + plaque(K0, r * m, -.76, -.50, .05, "plastique_blanc")
        for dx, da in ((.62, -1.0), (.62, -1.75)):                          # deux bornes a vis, pattes noires et fils
            r = K0.dessus(X.rect(.62, .34, .06, x0 + dx, ab + da)); p = p + plaque(K0, r * m, -1.02, -.84, .04, "plastique_noir")
        A = K0.point(np.array([K0.dessus([(x0 + .62, ab - 1.0)])[0], K0.dessus([(x0 + .62, ab - 1.75)])[0]]) * m, -.98)
        for i, z in enumerate(A): z = z.copy(); p = p + X.cable([z, z + [c * .25, -.25, -.45], z + [c * (.7 + .3 * i), -1.0, -1.3], z + [c * (1.1 + .4 * i), -1.9, -2.0]], .045, 6, "gaine_noire", pas=.9)
    return p


# ================================================================== glaces laterales
def aerateur(K, C, cote):
    """piece noire du coin avant bas des glaces laterales (sortie de desembuage), derriere le verre, avec ses deux vis claires [P]"""
    D = T.serre(T.decale(T.direct(C), -.17), .3, .3); P = K.point(D); av = D[:, 1].max(); y = P[:, 1]; bas = int(np.where((D[:, 1] > av - 4.2) & (D[:, 1] < av - 3.2), y, 99).argmin()); hau = int(np.where((D[:, 1] > av - 1.9) & (D[:, 1] < av - .9), y, -99).argmax()); n = len(D); q = D[[(bas + i) % n for i in range((hau - bas) % n + 1)]]; r = D[[(hau + i) % n for i in range((bas - hau) % n + 1)]]; q = q if len(q) < len(r) else r
    a, b = q[-1], q[0]; m = (a + b) / 2; ce = q.mean(0); w = ce - m; w /= np.linalg.norm(w); t = np.linspace(0, 1, 9)[1:-1]; arc = a + (b - a) * t[:, None] + w * (.55 * np.sin(math.pi * t))[:, None]; q = np.r_[leger(K, q, .02, 1.2, False), arc]; p = plaque(K, q, -.80, -.53, .05, "plastique_noir")
    for f in (.30, .78): z = a + (b - a) * f + w * 1.0; M = T.reperes(K, z[None], -.80)[0] @ rot("X", 180); p = p + revolution([(-.02, .16), (.03, .16), (.055, .12), (.055, 0)], 12, "plastique_blanc").T(M)
    return p


def laterale(L, nom, base, lib, os_, atl, ecl, ref):
    k, c = F.contour(nom); L.append(dict(p=lames(base, [(k, leger(k, T.decale(c, -.12), .016, 3.0), -.47, -.02, (2.4, 3.2), "vitre")]), nom=base, os_=os_, libelle=lib, ref="[M] [R]", eclate=ecl, atlas="V")); e = np.array(ecl, float)
    L.append(dict(p=anneau(k, leger(k, c, .010, 2.4), JOINT_LAT, "joint_noir"), nom=base + "_JOINT", os_=os_, libelle="Joint noir de la glace, affleurant entre le verre et la tôle", ref="[M] [P]", eclate=tuple(e * .6), atlas=atl))
    L.append(dict(p=anneau(k, leger(k, c, .02, 3.0), CADRE_LAT, CREME), nom=base + "_CADRE_INT", os_=os_, libelle="Encadrement intérieur de la glace : embrasure évasée claire, sa collerette recouvre la garniture", ref="[P] [E] pour la profondeur", eclate=tuple(-e * .45), atlas="D" if atl == "D" else "C", densite=.8))
    L.append(dict(p=aerateur(k, c, F.cote(nom)), nom=base + "_AERATEUR", os_=os_, libelle="Sortie d'air noire du coin avant : elle désembue la glace", ref="[P] forme, rôle [E]", eclate=tuple(-e * .25), atlas="D" if atl == "D" else "C"))
    return k, c


def laterales(L):
    k, c = laterale(L, "vitre_droite", "VITRE_DROITE", "Glace latérale droite du poste de pilotage", "FUSELAGE", "A", (-16, 3, 0), "[M]")
    D = T.serre(T.decale(c, .5), .2, .2); LD = T.longueur(T.serre(c, .2, .2)); base = T.serre(c, .2, .2); W = T._dehors(base); s = 2.72 + 1.90 * np.arange(17); s0 = _origine_droite(k, base, LD); r1 = T.au_long(base, s0 + s) + .5 * np.stack([np.interp((s0 + s) % LD[-1], LD, np.r_[W[:, i], W[:1, i]]) for i in (0, 1)], 1)
    haut = np.stack([np.interp(np.arange(8), [0, 7], [-18.40, -17.80]), -131.9 - 2.07 * np.arange(8)], 1); ar1 = np.stack([-15.47 + 1.82 * np.arange(9), np.interp(np.arange(9), [0, 8], [-144.25, -144.6])], 1); ar2 = np.stack([-15.65 + 1.82 * np.arange(8), np.full(8, -146.0)], 1)
    L.append(dict(p=seme(k, np.r_[r1, haut, ar1, ar2], .24, .010), nom="VITRE_DROITE_VIS", os_="FUSELAGE", libelle="Vis du cadre de la glace latérale droite : une rangée devant, deux en haut et à l'arrière", ref="[M] N961PG", eclate=(-20, 4, 0), atlas="A", niv=1, ouvert=1))
    k, c = laterale(L, "vitre_pilote", "VITRE_PILOTE", "Glace de la porte pilote", "PORTE_PILOTE", "D", (16, 3, 0), "[M]")
    P = T.le_long(T.serre(c, .3, .3), PAS, .45); L.append(dict(p=seme(k, P, .22, .009), nom="VITRE_PILOTE_VIS", os_="PORTE_PILOTE", libelle="Petites vis affleurantes tout autour de la glace de la porte pilote", ref="[M] N330KT, F-HAHF", eclate=(20, 4, 0), atlas="D", niv=1, ouvert=1))


def _origine_droite(k, base, L):
    """abscisse du point du contour de la glace droite d'ou les vis ont ete relevees : le premier point du contour commun (coin avant)"""
    q = F.contour("vitre_droite")[1][0]; return float(L[int(np.linalg.norm(base - q, axis=1).argmin())])


# ================================================================== hublots
CADRE_H = [(-.10, -.36), (-.34, -2.26), (-.15, -2.31), (-.12, -2.46), (.06, -2.51), (.10, -2.66), (.45, -2.75), (1.07, -2.75), (1.15, -2.69), (1.15, -2.61), (.28, -2.55)]
JOINT_H = [(.30, -.066), (.02, -.008), (-.15, -.012), (-.15, -.34)]


def hublot(nom, base):
    """glace d'un hublot : vitre exterieure bombee et vitre interieure"""
    k, c = F.contour(nom); return lames(base, [(k, leger(k, T.decale(c, -.28), .03, 3.4), -2.22, -2.10, (3.2, 3.6), "vitre_cabine"), (k, leger(k, T.decale(c, -.12), .02, 3.0), -.33, -.03, (2.8, 3.2), "vitre_cabine")])


def cadre_hublot(nom, dz=0.0):
    k, c = F.contour(nom); pr = [(e, d if d > -2.6 else d + dz) for e, d in CADRE_H]; return anneau(k, leger(k, c, .026, 3.2), pr, CREME)


def pave(nom):
    """pave tactile noir au bas du hublot (opacite de la vitre) : trapeze a coins hauts arrondis, devant la vitre interieure"""
    k, c = F.contour(nom); P = k.point(c); b = c[P[:, 1] < P[:, 1].min() + .25].mean(0); s = 1 if F.cote(nom) > 0 else -1; q = np.array([(0, .05), (1.18, .05), (1.0, 1.10), (-1.0, 1.10), (-1.18, .05)][1:]); q = T.arrondi(q, [.05, .32, .32, .05], .12); C = np.stack([b[0] + s * q[:, 1], b[1] + q[:, 0]], 1); return k, C, b, s


def etiquette_pave(nom, piece, k, b, s):
    c = F.cote(nom); q = np.array([[b[0] + s * .50, b[1]]]); o = k.point(q, -2.58)[0]; n = -k.normale(q)[0]; DECORS.append(dict(nom="pave_" + nom.lower(), sur=piece, o=tuple(o), n=tuple(n), x=(0, 0, c), l=1.72, h=.64, plat="mediane", libelle="Repères du réglage d'opacité du hublot", ref="[P]"))


def hublots(L):
    AV, AR = ("F1", "R1"), ("F2", "R3", "R4"); lieu = dict(F1="premier hublot gauche", F2="deuxième hublot gauche", F3="hublot de la porte de cabine", R1="premier hublot droit", R2="hublot de l'issue de secours", R3="troisième hublot droit", R4="quatrième hublot droit"); os_ = dict(F3="PORTE_CABINE", R2="ISSUE")
    for h in ("F1", "F2", "F3", "R1", "R2", "R3", "R4"):
        c = F.cote(h); L.append(dict(p=hublot(h, "VITRE_HUBLOT_" + h), nom="VITRE_HUBLOT_" + h, os_=os_.get(h, "FUSELAGE"), libelle="Vitres du " + lieu[h] + " : glace extérieure bombée et vitre intérieure", ref="[M] [R]", eclate=(16 * c, 3, 0), atlas="V"))
    for noms, suf, g, atl in ((AV, "AV", "FUSELAGE", "A"), (AR, "AR", "FUSELAGE", "B"), (("F3",), "F3", "PORTE_CABINE", "D"), (("R2",), "R2", "ISSUE", "D")):
        p = Piece()
        for h in noms: k, c = F.contour(h); p = p + anneau(k, leger(k, c, .016, 2.8), JOINT_H, "joint_noir")
        L.append(dict(p=p, nom="VITRE_HUBLOT_JOINT_" + suf, os_=g, libelle="Joint noir de hublot, affleurant entre la vitre et la tôle", ref="[M] [P]", eclate=(0, 9, 0) if len(noms) > 1 else (9 * F.cote(noms[0]), 2, 0), atlas=atl))
    for noms, suf, g, atl in ((AV + AR, "FUS", "FUSELAGE", "C"), (("F3",), "F3", "PORTE_CABINE", "D"), (("R2",), "R2", "ISSUE", "D")):
        p, t = Piece(), Piece(); piece = "VITRE_HUBLOT_PAVE_" + suf
        for h in noms:
            p = p + cadre_hublot(h, -.15 if h == "R2" else 0.0); k, C, b, s = pave(h); t = t + plaque(k, C, -2.58, -2.36, .05, "ecran"); etiquette_pave(h, piece, k, b, s)
        L.append(dict(p=p, nom="VITRE_HUBLOT_CADRE_" + suf, os_=g, libelle="Embrasure claire de hublot, à filets, avec sa collerette sur la garniture", ref="[P] profondeur [R]", eclate=(0, -8, 0) if len(noms) > 1 else (-8 * F.cote(noms[0]), 0, 0), atlas=atl, densite=.8))
        L.append(dict(p=t, nom=piece, os_=g, libelle="Pavé tactile qui règle l'opacité du hublot", ref="[P]", eclate=(0, -12, 0) if len(noms) > 1 else (-12 * F.cote(noms[0]), 0, 0), atlas=atl))


# ================================================================== joints de tole du cadre (peints)
def _ligne(P, pas=1.5):
    """points H -> ligne subdivisee et projetee sur la peau"""
    P = np.asarray(P, float); Q = [P[:1]]
    for p, q in zip(P[:-1], P[1:]): n = max(1, math.ceil(np.linalg.norm(q - p) / pas)); Q.append(p + (q - p) * (np.arange(1, n + 1) / n)[:, None])
    Q = np.concatenate(Q); return S.point(np.arctan2(Q[:, 0], Q[:, 1] - S.YC(Q[:, 2])), Q[:, 2]).tolist()


def LIGNES():
    R = []; j = lambda P, l=.05: R.append(dict(genre="joint", largeur=l, P=_ligne(P)))
    for c in (1, -1):
        m = np.array([c, 1, 1]); j(np.array([(24.91, 15.31, -107.83), (25.58, 13.0, -108.11), (25.81, 11.64, -109.03), (25.1, 9.3, -106.7)]) * m); j(np.array([(18.45, 28.95, -128.5), (18.6, 28.95, -129.2), (17.7, 30.3, -131.5)]) * m)
    j([(25.81, 11.64, -109.03), (25.53, 13.46, -111.89)]); j([(17.7, 30.3, -131.5), (19.0, 29.6, -133.5), (20.1, 28.4, -133.4)])
    j([(-25.81, 11.64, -109.03), (-25.70, 12.6, -110.6), (-25.53, 13.41, -112.38), (-25.74, 12.18, -112.72), (-25.82, 11.48, -113.13), (-25.91, 10.03, -113.78), (-26.02, 8.81, -114.58), (-26.06, 8.06, -116.07)]); j([(-25.71, 12.23, -114.98), (-25.82, 11.48, -113.13)])
    j([(-17.7, 30.3, -131.5), (-18.8, 29.75, -133.1), (-19.5, 29.3, -134.6), (-19.74, 29.15, -135.78), (-21.06, 27.48, -135.75)]); j([(-20.42, 28.92, -146.92), (-21.97, 26.57, -146.70), (-23.40, 23.60, -146.60), (-24.51, 20.34, -146.49), (-25.24, 17.10, -146.37), (-25.75, 13.55, -146.30)])
    C, _ = arc_haut(); R.append(dict(genre="joint", largeur=.05, P=K0.point(C[::3]).tolist())); return R


# ================================================================== module
def pieces():
    L = []; DECORS.clear(); pare_brise(L); laterales(L); hublots(L)
    return L
