# -*- coding: utf-8 -*-
"""Module `vitrage` : pare-brise, glace laterale droite, glace de la porte pilote, sept hublots, issue de secours.
Repere H = (x, y, a) en pouces ; carte (u, a) : developpement de la peau vu de dehors ; e = ecart hors du contour d'une ouverture (negatif : devant le verre), d = hauteur hors de la peau (negatif : vers la cabine).
Tout se deduit de F.contour(...) : si les contours communs sont corriges, le module suit.
Mesures : photos redressees dans la carte de chaque ouverture (N330KT, F-HAHF, N961PG calees ; TBM 960 et 980 de face, calees par moi). Profondeurs des encadrements : parallaxe entre deux photos. Vis du cadre au pas de 50 mm (1,97 in).
Vis et mastic du cadre : decalcomanies de relief (planche commun/tole, lettre H), donc de la couleur de la peinture dessous. Joints des glaces et filets des hublots : bandes opaques nettes (planche commun/bandes, lettre R), les memes dans toutes les livrees."""
import math, importlib
import numpy as np
from geo import *
import formes as X
import tolerie as T
import surface_fuselage as S
import cotes_fuselage as F
import maille_peau as MP
import bandes_lisses as BL
import rubans as RB

J = F.JEU; G_, D_ = 1, -1
K0 = BL.Carte(0)                                  # carte du toit et du pare-brise : u vers la droite de l'avion (u = -x pres de l'axe) ; elle suit la surface lisse, celle des toles maillees
PAS = 1.97                                        # 50 mm
DECORS = []
CREME, NOIR, GRIS = "garniture_claire", "garniture_noire", "garniture_grise"


# ================================================================== outils : contours
def contour(nom, e=0.0):
    """contour commun d'une ouverture de la peau avant, dans sa carte posee sur la surface lisse"""
    k, c = F.contour(nom, e); return BL.lisse(k), c


def leger(K, C, tol=.014, lmax=2.6, ferme=True, plan=None):
    """contour allege : le moins de points possible pour que la corde s'ecarte de moins de tol de la peau, segments de lmax au plus. Garde les coins vifs. plan : tolerance plus serree dans le plan de la tole (coins des hublots)."""
    C = T.serre(T.propre(T.direct(C)), .35, .35) if ferme else T.serre(np.asarray(C, float), .35, .35, False)
    if ferme:
        e0, e1 = C - np.roll(C, 1, 0), np.roll(C, -1, 0) - C; an = np.abs(np.arctan2(e0[:, 0] * e1[:, 1] - e0[:, 1] * e1[:, 0], (e0 * e1).sum(1))); C = np.roll(C, -int(an.argmax()), 0); D = np.r_[C, C[:1]]
    else:
        D = C
    P = K.point(D); N = K.normale(D) if plan else None; L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; I = [0]; n = len(D) - 1
    while I[-1] < n:
        i = I[-1]; j = i + 1
        while j < n and L[j + 1] - L[i] <= lmax:
            w = P[j + 1] - P[i]; l = np.linalg.norm(w); m = P[i + 1:j + 1] - P[i]
            if np.linalg.norm(np.cross(m, w), axis=1).max() / max(l, 1e-9) > tol: break
            if plan and np.abs(m @ np.cross(w / max(l, 1e-9), N[i])).max() > plan: break
            j += 1
        I.append(j)
    return D[I[:-1]] if ferme else D[I]


def courbe(C, pas=.1):
    """contour ferme repasse par une courbe lisse (cubique periodique) qui garde tous ses points : F.contour n'en a qu'un tous les .3 a .55 in, trop peu pour des coins vus de pres"""
    C = T.serre(T.propre(T.direct(C)), .7, .7); n = len(C); i = np.arange(n); D = np.roll(C, -1, 0) - C; h = np.linalg.norm(D, axis=1); g = np.roll(h, 1); A = np.zeros((n, n)); A[i, i - 1] = g; A[i, i] = 2 * (g + h); A[i, (i + 1) % n] = h; D = D / h[:, None]; M = np.linalg.solve(A, 6 * (D - np.roll(D, 1, 0))); Q = []
    for j in range(n): k = (j + 1) % n; m = max(1, math.ceil(h[j] / pas)); t = (np.arange(m) / m * h[j])[:, None]; r = h[j] - t; Q.append((M[j] * r ** 3 + M[k] * t ** 3) / (6 * h[j]) + (C[j] / h[j] - M[j] * h[j] / 6) * r + (C[k] / h[j] - M[k] * h[j] / 6) * t)
    return np.concatenate(Q)


def vers(ce, P, lignes):
    """pour chaque point P, le point de la premiere ligne brisee rencontree en allant de ce vers P : place les levres d'un encadrement sans que les rayons se croisent aux coins"""
    P = np.asarray(P, float); d = P - ce; d /= np.linalg.norm(d, axis=1, keepdims=True); t = np.full(len(P), np.inf)
    for l in lignes:
        l = np.asarray(l, float) - ce; A, E = l[:-1], np.diff(l, axis=0); de = d[:, None, 0] * E[None, :, 1] - d[:, None, 1] * E[None, :, 0]; de = np.where(np.abs(de) < 1e-12, 1e-12, de); q = (A[:, 0] * E[:, 1] - A[:, 1] * E[:, 0])[None] / de; s = (A[None, :, 0] * d[:, None, 1] - A[None, :, 1] * d[:, None, 0]) / de
        t = np.minimum(t, np.where((s > -1e-6) & (s < 1 + 1e-6) & (q > 0), q, np.inf).min(1))
    return ce + d * np.where(np.isfinite(t), t, 0)[:, None], np.isfinite(t)


def lisse_boucle(C, l=.5, pas=.15):
    """boucle fermee dont les coins sont fondus sur une longueur l"""
    C = np.asarray(C, float); n = int(T.longueur(C)[-1] / pas); Q = T.au_long(C, np.arange(n) * T.longueur(C)[-1] / n); m = int(3 * l / pas); g = np.exp(-.5 * (np.arange(-m, m + 1) * pas / l) ** 2); g /= g.sum(); return np.stack([np.convolve(np.r_[Q[-m:, i], Q[:, i], Q[:m, i]], g, "valid") for i in (0, 1)], 1)


def prolonge(L, l=3.0):
    """ligne ouverte allongee de l aux deux bouts"""
    L = np.asarray(L, float); a, b = L[0] - L[1], L[-1] - L[-2]; return np.r_[[L[0] + a / np.linalg.norm(a) * l], L, [L[-1] + b / np.linalg.norm(b) * l]]


def coupe(C, p, n):
    """partie du contour C situee du cote ou (q - p).n > 0"""
    C = np.asarray(C, float); n = np.asarray(n, float); h = (C - p) @ n; Q = []
    for i in range(len(C)):
        j = (i + 1) % len(C)
        if h[i] >= 0: Q.append(C[i])
        if (h[i] >= 0) != (h[j] >= 0): Q.append(C[i] + (C[j] - C[i]) * h[i] / (h[i] - h[j]))
    return T.propre(np.array(Q))


def rect_ua(u0, u1, a0, a1, r=.2):
    """rectangle a coins arrondis dans la carte"""
    return T.arrondi([(u0, a0), (u1, a0), (u1, a1), (u0, a1)], r, max(.08, r * .45))


def sur(C, L, s):
    """points d'une ligne ouverte aux abscisses s (L : abscisses de ses points)"""
    return np.stack([np.interp(s, L, C[:, i]) for i in (0, 1)], 1)


def pouces(K, C):
    """abscisses des points d'une ligne ouverte comptees sur la peau, en vrais pouces : la carte K0 n'est pas isometrique sur la verriere (jusqu'a 14 % d'ecart le long du bord arriere du pare-brise)"""
    return np.r_[0, np.cumsum(np.linalg.norm(np.diff(K.point(C), axis=0), axis=1))]


def reg(s0, s1, pas=PAS):
    """abscisses regulieres de s0 a s1, pas le plus proche du pas demande"""
    return np.linspace(s0, s1, max(1, round(abs(s1 - s0) / pas)) + 1)


# ================================================================== outils : solides
def couronne(K, R, D, fins="joint_noir", ferme=True, bouts=True):
    """Solide de section fermee : R (points, m, 2) places dans la carte K, D (points, m) hauteurs. fins : une finition, une liste par segment de profil, ou une fonction (i, q) -> finition."""
    R = np.asarray(R, float); k, m = R.shape[:2]; D = np.broadcast_to(np.asarray(D, float), (k, m)); V = K.point(R.reshape(-1, 2), D.ravel()); L = T.longueur(R[:, 0], ferme); e = np.linalg.norm(R - R[:, :1], axis=2)[0]; pp = np.stack([e, D[0]], 1); pp = np.r_[pp, pp[:1]]; H = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pp, axis=0), axis=1))]
    i0 = k // 3; a, b = R[i0], R[(i0 + 1) % k]; g = b.mean(0) - a.mean(0); g = np.array([g[1], -g[0]]) / np.linalg.norm(g); x = (a - a[0]) @ g; y = D[i0]; s = .5 * float((x * np.roll(y, -1) - np.roll(x, -1) * y).sum())
    fi = fins if callable(fins) else (lambda i, q: fins) if isinstance(fins, str) else (lambda i, q: fins[q]); Q, U, M = [], [], []
    for i in range(k if ferme else k - 1):
        j = (i + 1) % k; b = math.floor(L[i] / 90.0) * 500.0
        for q in range(m):
            r = (q + 1) % m; f = (i * m + q, j * m + q, j * m + r, i * m + r); u = [(b + L[i], H[q]), (b + L[i + 1], H[q]), (b + L[i + 1], H[q + 1]), (b + L[i], H[q + 1])]
            if s > 0: f, u = f[::-1], u[::-1]
            Q.append(f); U.append(u); M.append(fi(i, q))
    if not ferme and bouts:
        for i, sg in ((0, 1), (k - 1, -1)):
            f = [i * m + q for q in range(m)]; g = R[min(i + 1, k - 1)] - R[max(i - 1, 0)]; g = g.mean(0); g = np.array([g[1], -g[0]]) / np.linalg.norm(g); u = [(9000 + sg * 40 + float((R[i, q] - R[i, 0]) @ g), float(D[i, q])) for q in range(m)]; f, u = (f, u) if (sg > 0) == (s > 0) else (f[::-1], u[::-1]); Q.append(tuple(f)); U.append(u); M.append(fi(min(i, k - 2), 0))
    return Piece().ajoute(V, Q, U, M)


def anneau(K, C, prof, fins="joint_noir", ferme=True, bouts=True, dz=0.0):
    """Section prof = [(e, d), ...] le long du contour C de la carte K ; prof peut varier : tableau (points, m, 2). dz : hauteur ajoutee, par point."""
    C = np.asarray(C, float); pr = np.asarray(prof, float); pr = np.broadcast_to(pr, (len(C),) + pr.shape) if pr.ndim == 2 else pr; W = T._dehors(C, ferme)
    return couronne(K, C[:, None] + pr[..., :1] * W[:, None], pr[..., 1] + np.broadcast_to(dz, len(C))[:, None], fins, ferme, bouts)


def stations(s, table):
    """profils interpoles : table [(abscisse, [(e, d), ...]), ...] -> tableau (len(s), m, 2)"""
    x = np.array([t[0] for t in table], float); P = np.array([t[1] for t in table], float); return np.stack([np.stack([np.interp(s, x, P[:, q, i]) for i in (0, 1)], 1) for q in range(P.shape[1])], 1)


def plaque(K, C, d0, d1, b=.04, fin="plastique_noir", dessous=True):
    """petite plaque epousant la peau : contour C, faces a d1 (cote peau) et d0 (cote cabine), aretes cassees de b sur la face d0 (et sur d1 si dessous=False)."""
    C = T.propre(T.direct(C)); n = len(C); I = T.decale(C, -b); V = np.concatenate([K.point(I, d0), K.point(C, d0 + b), K.point(C, d1 - (0 if dessous else b)), K.point(C if dessous else I, d1)]); m = 3 if dessous else 4; V = V[:m * n]; L = T.longueur(C); Q, U = [], []
    Q.append(tuple(range(n))[::-1]); U.append([(-x, y) for x, y in I[::-1]]); Q.append(tuple((m - 1) * n + i for i in range(n))); U.append([(x + 60, y) for x, y in (C if dessous else I)])
    for i in range(n):
        j = (i + 1) % n
        for q in range(m - 1): Q.append((q * n + i, q * n + j, (q + 1) * n + j, (q + 1) * n + i)); U.append([(200 + L[i], q * .5), (200 + L[i + 1], q * .5), (200 + L[i + 1], q * .5 + .5), (200 + L[i], q * .5 + .5)])
    return Piece().ajoute(V, Q, U, fin)


# ================================================================== outils : tole reelle, vis et mastic en relief, joints en bandes opaques
_TOLES = {}


def _sol(quoi):
    """facettes du dehors de la tole qui porte vis, mastic et levres : "peau" (troncon avant), "porte" (porte pilote) ou un objet garde sous ce nom"""
    if quoi not in _TOLES:
        import bpy
        if quoi == "peau": m = importlib.import_module("pieces_fus_peau"); O = [m.panneau_peau("_essai_vitrage_" + c, "AV", c) for c in "GD"]
        else: m = importlib.import_module("pieces_fus_porte_pilote"); O = [d["p"] for d in m.porte_tole()]
        _TOLES[quoi] = BL.Sol(O)
        for o in O: me = o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(me)
    return _TOLES[quoi]


def hauteur(quoi, P, N, l=.8):
    """hauteur de la tole maillee au-dessus des points P de la surface exacte (normales N)"""
    A = _sol(quoi).t; z = np.zeros(len(P))
    for i, (p, n) in enumerate(zip(P, N)):
        h = A.ray_cast((p + n * l).tolist(), (-n).tolist(), 2 * l)
        if h[0] is not None: z[i] = l - h[3]
    return z


def pose(quoi):
    """chantier de decalcomanies de relief sur une tole (bandes_lisses.Pose). La porte pilote est posee par son auteur sur la surface d'origine : ses normales aussi"""
    return BL.Pose(_sol(quoi), *([lambda P: S.normale(*BL.angle_de(P))] if quoi == "porte" else []))


def coque(p, nom):
    """objet Blender d'un maillage sans fond : le recalcul des normales de geo.en_maillage retourne au hasard des coques ouvertes ; on garde le sens ecrit"""
    return objet(p, nom, recalcul=False)


def filet_net(k, c, pr, garde, bande):
    """joint ou filet d'une glace : les nappes visibles (rangs `garde` du profil pr) d'un anneau pose sur le contour c, prises dans une bande opaque de commun/bandes : trait net a 30 cm (6 a 8 pixels par mm, au lieu de 1 sur la planche du fuselage) et sans peinture. Sens : la premiere nappe regarde dehors"""
    p = bandes(anneau(k, c, pr, "bande"), np.shape(pr)[-2], garde, len(c)); V = p.v; f = p.f[0]
    if np.cross(V[f[1]] - V[f[0]], V[f[2]] - V[f[0]]) @ k.normale(c[:1])[0] < 0: p.f, p.uv = [tuple(q[::-1]) for q in p.f], [u[::-1] for u in p.uv]
    b = RB.B[bande]; y = np.array([q[1] for u in p.uv for q in u]); h = b["haut_mm"] / 25.4; ou = (lambda z: min(2.0 / 25.4 + z - y.min(), .47 * h)) if bande == "joint_lisse" else (lambda z: z - (y.min() + y.max()) / 2)      # joint_lisse : a 2 mm du plan de moulage, dont l'arete ferait un trait clair au milieu du joint
    p.uv = [[((x - 500 * math.floor(x / 500)) * 25.4 / b["tuile_mm"], b["v0"] + (b["v1"] - b["v0"]) * (.5 + ou(z) / h)) for x, z in u] for u in p.uv]; return p


# ================================================================== pare-brise
def _pb():
    """contours utiles du pare-brise, cote gauche : (carte, contour, U = du coin bas interieur au coin haut interieur dans K0 (u = -x), les memes points dans H, bouts bas et haut du montant (H), demi-largeur du montant xm(a))"""
    K, C = contour("pare_brise_g"); D = T.serre(courbe(C), .25, .25); P = K.point(D); ib = int((P[:, 2] - 2 * P[:, 0]).argmax()); ih = int((-P[:, 2] - 2 * P[:, 0]).argmax()); Q = np.roll(D, -ib, 0); R = np.roll(P, -ib, 0); n = (ih - ib) % len(D)
    A, M = (R[:n + 1], np.r_[R[n:], R[:1]]) if R[:n + 1, 0].max() > 10 else (np.r_[R[n:], R[:1]][::-1], R[:n + 1]); M = M[np.argsort(M[:, 2])]; a0, a1 = P[ih, 2], P[ib, 2]; g = (M[:, 2] > a0 + .35) & (M[:, 2] < a1 - .35); xa, xx = M[g, 2], M[g, 0]
    return K, C, K0.de_points(A), A, P[ib], P[ih], lambda a: np.interp(a, xa, xx)


def couture():
    """couture basse du cadre dans K0, de l'extremite droite (V) a l'extremite gauche ; abscisse 0 au milieu"""
    t = np.linspace(-1.2915, 1.2915, 181); C = K0.de_theta(np.stack([t, S.a_couture(t)], 1)); L = T.longueur(C, False); return C, L - L[-1] / 2


ARC_HAUT = [(0, -125.7), (3, -125.72), (6, -125.9), (9, -126.3), (10.5, -126.65), (12, -127.2), (14, -128.3), (16, -129.65), (17.69, -131.12)]      # joint du haut du cadre (|x|, a) : moyenne des vues de face du 960 et du 980 et de N330KT [M]


def arc_haut():
    P = np.array(ARC_HAUT, float); x = np.linspace(-17.69, 17.69, 73); a = np.array(S.pchip(P[:, 0], P[:, 1])(np.abs(x)), float).ravel(); C = K0.dessus(np.stack([x, a], 1)); L = T.longueur(C, False); return C, L - L[-1] / 2


#   joints du cadre, lissés au ras de la tole : points H du cote gauche, moyenne de quatre photos (960, 980, N330KT, N961PG) recalees chacune sur le bord des glaces [M]. Sur une livree claire (F-HAHF) ils se lisent en traits gris fonce de .12 in, sur une livree foncee (N330KT) en traits clairs : la livree du modele est claire
POINTE, NOEUD, SOMMET = (25.90, 9.22, -106.15), (25.81, 11.65, -109.5), (25.53, 13.43, -112.05)              # pointe du V, pied de la coupure, haut de la branche droite
COUPURE = [(25.02, 15.15, -108.5), (25.38, 14.0, -108.72), (25.69, 12.55, -108.98), NOEUD]; COIN_HAUT = [(18.45, 28.88, -128.5), (18.57, 28.97, -129.25), (17.69, 30.2, -131.12)]      # du coin bas et du coin haut du verre vers les joints
ARRIERE_D = [(25.81, 13.22, -147.03), (25.51, 16.08, -147.04), (25.09, 18.85, -147.05), (24.45, 21.63, -147.07), (23.53, 24.23, -147.09), (22.52, 26.25, -147.11), (21.32, 28.09, -147.13), (20.72, 28.88, -147.15)]      # droit comme le bord arriere de la glace et ses deux rangees de vis


#   vis du cadre : rangee de la couture (vrais pouces depuis l'axe, a .5 in de la couture ; sept photos redressees le long de la couture), bord arriere du verre (hauteurs y), coin bas, rangee espacee le long de la porte pilote, coin de la glace droite [M] ecart entre photos de .1 a .4 in
VIS_COUTURE = [1.1, 3.2, 5.2, 7.3, 9.2, 11.1, 13.0, 15.0, 17.0, 19.05, 21.1, 23.2, 25.45, 27.55, 29.6, 31.5]; VIS_ARRIERE = [17.0, 18.05, 19.18, 20.27, 21.39, 22.53, 23.65, 24.73, 25.78, 26.91, 27.88]
VIS_COIN = [(25.82, 10.2, -106.5), (22.85, 15.17, -101.4), (23.85, 14.33, -102.6), (24.75, 13.2, -104.1), (25.3, 12.16, -105.3), (25.45, 12.48, -106.65), (25.44, 13.65, -108.2), (25.22, 14.72, -109.75), (24.83, 15.8, -111.35), (25.78, 11.36, -108.1), (25.69, 12.6, -110.0)]
VIS_PORTE = [(25.43, 13.97, -111.95), (25.01, 15.39, -113.2), (24.65, 16.38, -114.4), (23.95, 18.28, -117.15), (23.26, 20.18, -119.95), (22.57, 22.09, -122.65), (21.80, 24.05, -125.2), (21.03, 25.92, -127.85), (20.2, 27.7, -130.45)]; VIS_POINTE_D = [(25.24, 14.6, -112.45)]


def trace(P, c=1):
    """points H releves a gauche -> ligne de K0 (c = -1 : la symetrique, a droite)"""
    return K0.de_points(np.asarray(P, float) * [c, 1, 1])


def panneau_droit():
    """contour H du panneau de tole de la glace droite, du haut de la branche du V au joint du haut du cadre : parallele au bord de la glace, a 2,1 in devant, 1,8 in dessous, 2,25 in dessus [M] 980 et N961PG ; coins arriere arrondis de .4 in [P] 980"""
    K, C = F.contour("vitre_droite"); D = T.serre(C, .3, .3); W = T._dehors(D)[::-1]; D = D[::-1]; H = K.point(D); k = int(H[:, 1].argmax()); D, W, H = (np.roll(q, -k, 0) for q in (D, W, H)); n = np.arange(len(D))      # parcours : haut avant, bord avant, bas, arriere, haut
    i0 = int(np.nonzero(H[:, 1] < 12.2)[0][0]); i1 = int(np.nonzero((n > i0) & (H[:, 2] < -138.7))[0][0]); bas = D[i0:i1] + np.interp(-D[i0:i1, 1], [117.7, 122.7], [2.12, 1.80])[:, None] * W[i0:i1]
    m = np.nonzero((n > i1) & (H[:, 1] > 26) & (H[:, 2] > -142.2) & (H[:, 2] < -135.7))[0]; haut = D[m] + 2.25 * W[m]; loin = lambda p, q, a: q + (q - p) * (a - q[1]) / (q[1] - p[1]); r = np.array(ARRIERE_D) * [-1, 1, 1]
    c0, c1 = K.point(np.linspace(bas[-1], loin(bas[-9], bas[-1], -147.03), 9)[1:]), K.point(np.linspace(loin(haut[8], haut[0], -147.16), haut[0], 7)[:-1]); r = r[(r[:, 1] > c0[-1, 1] + .25) & (r[:, 1] < c1[0, 1] - .25)]
    e = .42; rond = lambda p, c, q: (lambda a, b: np.array([(1 - t) ** 2 * a + 2 * t * (1 - t) * c + t * t * b for t in np.linspace(0, 1, 6)]))(c + (p - c) * e / np.linalg.norm(p - c), c + (q - c) * e / np.linalg.norm(q - c)); loin_ = lambda L, c: L[np.linalg.norm(L - c, axis=1) > e + .05]
    c0, c1 = np.r_[loin_(c0, c0[-1]), rond(c0[-2], c0[-1], r[0])], np.r_[rond(r[-1], c1[0], c1[1]), loin_(c1, c1[0])]
    return np.concatenate([[np.array(SOMMET) * [-1, 1, 1]], K.point(bas), c0, r, c1, K.point(haut), np.array([(19.25, 29.47, -134.5), (18.75, 29.62, -133.0), (18.2, 29.93, -131.85)]) * [-1, 1, 1]])


def dehors(C, nom, e, pas=.02):
    """partie de la ligne C de K0 situee hors de l'ouverture nom decalee de e"""
    C = np.asarray(C, float); L = T.longueur(C, False); s = np.unique(np.r_[L, np.arange(0, L[-1], pas)]); Q = T.au_long(C, s, False); k, c = F.contour(nom, e); m = ~T.dedans(k.de_points(K0.point(Q)), c); i = np.nonzero(m)[0]; i0, i1 = i[0], i[-1]; g = (L > s[i0] + .05) & (L < s[i1] - .05); return np.r_[Q[i0:i0 + 1], C[g], Q[i1:i1 + 1]]


def joints_cadre():
    """joints du cadre dans K0 : [(ligne, demi-largeur par point, fin), ...]. Trait large (.12 in) : de la porte pilote a la pointe gauche du V, la couture, la pointe droite, le haut de la branche droite. Joints fins : le tour du panneau de la glace droite puis le joint du haut jusqu'a la porte pilote ; coupures aux coins du pare-brise et de la glace droite"""
    CC, _ = couture(); CC = CC[::-1]; CA, _ = arc_haut(); s, n = np.array(SOMMET), np.array(NOEUD); g = dehors(trace([POINTE, NOEUD, SOMMET, (25.19, 14.81, -114.1), (24.9, 15.5, -115.1)]), "pilote", J + .012)[::-1]; d = trace([POINTE, NOEUD, s + (s - n) * .015], -1)
    h = dehors(trace([COIN_HAUT[2], (19.05, 29.5, -133.15), (20.07, 28.45, -133.35), (20.6, 27.9, -133.45)]), "pilote", J + .012); fin = np.r_[K0.de_points(panneau_droit()), CA[::2], h[1:]]
    R = [(np.r_[g, CC, d], np.r_[np.full(len(g) - 1, .056), .058, np.full(len(CC), .062), .058, .056, .056], False), (fin, .044, True)]
    for c, v in ((1, "pare_brise_g"), (-1, "pare_brise_d")): R += [(dehors(trace(COUPURE, c), v, .03), .054, False), (dehors(trace(COIN_HAUT, c), v, .03), .044, True)]
    return R + [(dehors(trace([(25.70, 12.3, -115.65), (25.82, 11.5, -113.78)], -1), "vitre_droite", .03), .044, True), (dehors(trace([(19.72, 29.35, -136.55), (20.3, 28.72, -136.5), (21.15, 27.6, -136.4)], -1), "vitre_droite", .03), .044, True)]


#   joints : filet noir de 3 mm qui couvre la tranche du verre et mord de .03 in sur la tole (premier point : levre, posee par levre() sur les facettes ; dessous, la section rentre vers le verre) ; l'encadrement commence dessous. Largeur [M] N330KT en grand (.57 pixel par mm) : trait noir de 3 mm tout autour, puis la levre claire a l'arriere et en haut
JOINT_PB = [(.032, .006), (-.085, -.010), (-.105, -.09)]; JOINT_PB_MONTANT = [(.052, .008), (-.085, -.010), (-.155, -.42)]; E_PB = -.050
JOINT_PILOTE = [(.032, .006), (-.100, -.010), (-.122, -.37)]; JOINT_DROITE = [(.032, .006), (-.100, -.010), (-.112, -.12)]; E_LAT = -.066
#   hublots : de la tole vers la glace, un filet clair de 3 mm a peine bombe, puis, vue a travers la glace, une tranche grise de 10 mm de profondeur, puis un second filet clair de 2,5 mm au bord de l'encadrement ; au-dela tout est sombre [M] N330KT (filets beiges, reflet d'horizon sans coupure) et N961PG (filet argente, tranche grise)
FILET_H = [(.020, -.024), (-.040, .000), (-.120, -.017), (-.10, -.06)]; LEVRE_H = [(-.138, -.440), (-.236, -.514), (-.20, -.56)]; TRANCHE_H = [(-.120, -.017), (-.141, -.448)]
FOND = [(1.13, -2.755), (1.15, -2.60)]                                                                        # collerette posee sur la garniture (F.COLLERETTE) ; le bord de la garniture (coupee a e = .8, d de -2.5 a -2.6) entre dans l'encadrement


def levre(K, C, pr, quoi="peau"):
    """profil de joint, un par point de C, dont la levre (premier point) passe .008 in au-dessus des facettes de la tole, aux points comme entre eux : le bord vu est la courbe du joint, pas le polygone du trou"""
    pr = np.array(np.broadcast_to(np.asarray(pr, float), (len(C),) + np.shape(pr)[-2:])); n = len(C); Q = C + pr[:, 0, :1] * T._dehors(C); t = (np.arange(8) / 8)[:, None, None]; M = (Q[None] * (1 - t) + np.roll(Q, -1, 0)[None] * t).reshape(-1, 2); P, N = K.point(M), K.normale(M); z = np.clip(hauteur(quoi, P, N), -.02, .15).reshape(8, n); A, B = K.point(Q), K.normale(Q); pr[:, 0, 1] = z[0] + .008
    for _ in range(4): X_ = A + pr[:, 0, 1:] * B; Y = X_[None] * (1 - t) + np.roll(X_, -1, 0)[None] * t; f = np.maximum(z + .008 - ((Y.reshape(-1, 3) - P) * N).sum(1).reshape(8, n), 0).max(0); pr[:, 0, 1] += np.maximum(f, np.roll(f, 1))      # f : ce qui manque a chaque corde
    return pr


def repere_pb(LU, P):
    """abscisse normalisee du bord du verre gauche : 0 a 27,5 bord bas, 27,5 a 52,5 bord arriere, au-dela bord haut (72 au montant)"""
    n = len(P); i = int(P[:, 0].argmax()); j = i + int(P[i:, 2].argmin()); a, b = LU[i], LU[j]; return lambda s: np.where(s < a, 27.5 - (a - s), np.where(s < b, 27.5 + 25 * (s - a) / (b - a), 52.5 + (s - b)))


def pare_brise(L):
    K, C, U, P, Cb, Ch, xm = _pb(); ab, ah = Cb[2], Ch[2]; LU = T.longueur(U, False); W = T._dehors(U, False); W = W if (W[len(W) // 2] @ [-1, 0]) > 0 else -W; norme = repere_pb(LU, P)
    for nom, cote, lib in (("pare_brise_g", "G", "gauche, devant le pilote"), ("pare_brise_d", "D", "droit")):
        k, c = contour(nom, E_PB); o = reunit("VITRE_PB_" + cote, [verre(k, leger(k, c, .010, 2.6), -.47, -.02, (2.3, 2.7), 0, "vitre")]); L.append(dict(p=o, nom="VITRE_PB_" + cote, os_="FUSELAGE", libelle="Pare-brise " + lib + " : glace galbée chauffante, qui suit la forme du nez", ref="[M] [R]", eclate=(14 if cote == "G" else -14, 14, 16), atlas="V"))
    j = Piece(); _TOLES.pop("couvre", None)
    for nom in ("pare_brise_g", "pare_brise_d"):
        k, c = contour(nom); c = leger(k, courbe(c), .010, 3.2, plan=.006); X_ = k.point(c); m = (np.abs(np.abs(X_[:, 0]) - xm(X_[:, 2])) < .25) & (X_[:, 2] < ab - .25) & (X_[:, 2] > ah + .25); pr = np.where(m[:, None, None], np.array(JOINT_PB_MONTANT)[None], np.array(JOINT_PB)[None]); pr[~m & (X_[:, 2] > -103.4), 2, 1] = -.20; pr[~m & (X_[:, 2] < ah + 1.2) & (np.abs(X_[:, 0]) < 5.5), 2, 1] = -.16; j = j + filet_net(k, c, levre(k, c, pr), (0, 1), "joint_lisse")      # tranche plus profonde en bas et pres du montant : elle ferme l'interstice sous la tole, au-dessus de l'encadrement
    L.append(dict(p=coque(j, "VITRE_PB_JOINT"), nom="VITRE_PB_JOINT", os_="FUSELAGE", libelle="Joint noir des deux glaces du pare-brise, affleurant entre le verre et le cadre", ref="[M] [P]", eclate=(0, 8, 9), atlas="R", ouvert=1, part1=.6))
    # couvre-joint du montant central : bande plate rapportee, vissee par deux rangees
    a0, a1 = ab - .42, ah - .22; bord = lambda a: xm(np.clip(a, ah + .4, ab - .4)) - .045; z = np.linspace(a0 - .05, a1 + .05, 8); q = np.r_[[(bord(a0) - .05, a0)], np.stack([bord(z), z], 1), [(bord(a1) - .05, a1)]]; q = np.r_[q * [-1, 1], q[::-1]]; q = K0.dessus(np.stack([-q[:, 0], q[:, 1]], 1))
    o = BL.recale(T.tole("VITRE_PB_COUVRE_JOINT", K0, q, d0=-.02, d1=.045, maille=(1.5, 3.0), biseau=.03, bord=(1.6, 3.4))); _TOLES["couvre"] = BL.Sol([o])
    L.append(dict(p=o, nom="VITRE_PB_COUVRE_JOINT", os_="FUSELAGE", libelle="Couvre-joint central : bande plate vissée sur le montant, entre les deux glaces", ref="[M] sur deux photos de face", eclate=(0, 14, 13), atlas="A"))
    # cordons de la couture basse, du V, des coupures et des deux bouts du montant : relief de 2,6 mm, de la couleur de la peinture
    CC, LL = couture(); pm = pose("peau"); sur_tole = lambda c: K0.point(MP._dense(np.asarray(c, float), .15, False))
    for c, _, _ in joints_cadre(): pm.ligne(sur_tole(c), "mastic_peint", mini=.5)
    for av in (a0 + .05, a1 - .05): w = float(bord(av)) - .02; pm.ligne(sur_tole(K0.dessus([(-w, av), (0, av), (w, av)])), "mastic_peint", mini=.5)
    print("  cadre de pare-brise :", pm.bilan(), ";", pm.affleure(), "points remontes a fleur"); L.append(dict(p=pm.objet("VITRE_PB_MASTIC"), nom="VITRE_PB_MASTIC", os_="FUSELAGE", libelle="Cordons de mastic du cadre, peints avec la tôle : couture du nez jusqu\u0027à la pointe du V, coupures aux coins des glaces, tour du panneau de la glace droite, joint du haut, bouts du montant", ref="[M] N330KT : 3 mm", eclate=(0, 6, 8), atlas="H", niv=2, ouvert=1))
    # vis du cadre : places moyennes de quatre photos (N330KT, N961PG, 960, 980), abscisses en vrais pouces
    s = np.array(VIS_COUTURE); s = np.r_[-s[::-1], s]; R1 = T.decale(CC, 1.0, False); e = .5 if (R1[len(R1) // 2] - CC[len(CC) // 2])[1] < 0 else -.5; l = pouces(K0, CC); Q = [sur(T.decale(CC, e, False), l - l[-1] / 2, s)]
    CA, _ = arc_haut(); l = pouces(K0, CA); s = 1.0 + 2.0 * np.arange(9); s = np.r_[-s[::-1], s]; Q.append(sur(CA + [0, .62], l - l[-1] / 2, s))                               # rangee exterieure du haut, pres du joint
    a = reg(ab - 1.9, ah + 1.0, 1.9); pc = pose("couvre"); pc.vis(K0.point(np.r_[K0.dessus(np.stack([bord(a) - .41, a], 1)), K0.dessus(np.stack([-bord(a) + .41, a], 1))], .045), "vis_peinte_4")      # sur le couvre-joint
    k, c = contour("pare_brise_g", .5); c = T.serre(c, .1, .1); q = k.point(c); g = np.nonzero((q[:, 0] > 18.6) & (q[:, 2] < -109.5))[0]; g = g[np.argsort(q[g, 1])]; H = np.stack([np.interp(VIS_ARRIERE, q[g, 1], q[g, i]) for i in range(3)], 1)      # rangee interieure, a .5 in du verre : bord arriere
    g = np.nonzero((q[:, 1] > 27.5) & (q[:, 0] > Ch[0] + .3) & (q[:, 0] < 17.75))[0]; g = g[np.argsort(-q[g, 0])]; l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q[g], axis=0), axis=1))]; s = reg(0, l[-1] - .45, 1.98); H = np.r_[H, np.stack([np.interp(s, l, q[g, i]) for i in range(3)], 1)]      # puis bord haut
    for c in (1, -1): Q.append(K0.de_points(np.r_[np.array(VIS_COIN), H, np.array(VIS_PORTE if c > 0 else VIS_POINTE_D)] * [c, 1, 1]))
    pv = pose("peau"); pv.vis(K0.point(np.concatenate(Q)), "vis_peinte_4"); pv.p["H"] = pv.p["H"] + pc.p["H"]; print("  vis du cadre :", pv.bilan(), "; couvre-joint", pc.bilan())
    L.append(dict(p=pv.objet("VITRE_PB_VIS"), nom="VITRE_PB_VIS", os_="FUSELAGE", libelle="Vis à tête fraisée du cadre de pare-brise, noyées sous la peinture : seul se voit un creux de 4,5 mm ; pas de 50 mm sur la couture, 40 mm le long du verre", ref="[M] rangées relevées sur N330KT, F-HAHF, N961PG et sur les vues de face ; places vérifiées sur N330KT en grand, à 3 mm", eclate=(0, 16, 18), atlas="H", niv=1, ouvert=1))
    L.append(dict(p=cadre_pb(U, P, LU, W, norme), nom="VITRE_PB_CADRE_INT", os_="FUSELAGE", libelle="Encadrement intérieur du pare-brise : tranche grise, filet noir et lèvre claire ; sombre contre la casquette", ref="[M] lèvres par parallaxe entre deux photos, teinte claire vue du poste [P], fond [E]", eclate=(0, -9, -14), atlas="C", densite=.7))
    L.append(dict(p=montant_pb(ab, ah, xm), nom="VITRE_PB_MONTANT_INT", os_="FUSELAGE", libelle="Habillage intérieur du montant central, plus large que la bande extérieure", ref="[M] largeur et profondeur par parallaxe entre deux photos", eclate=(0, -7, -10), atlas="C"))
    L.append(dict(p=degivrage(U, W, LU, P, norme, ab, Cb[0]), nom="VITRE_PB_DEGIVRAGE", os_="FUSELAGE", libelle="Dégivrage électrique du pare-brise : borniers, barres d'alimentation claires, connecteurs et fils", ref="[M] sur les vues de face", eclate=(0, 4, 4), atlas="C"))


#   levre de l'encadrement du pare-brise : (abscisse normalisee, ecart e au verre, profondeur D), ajustee sur les vues de face du 960 et du 980 et sur N330KT [M] ; profondeur du bandeau du haut mal determinee (+- .5)
LEVRE_PB = np.array([(0, -.26, 1.25), (25, -.26, 1.25), (26.7, -.26, 1.9), (28.4, -.28, 2.0), (33.5, -.34, 2.03), (35.5, -.40, 2.05), (38.4, -.54, 2.12), (41.4, -.68, 2.20), (43.6, -.78, 2.24), (45.4, -.86, 2.28), (47.6, -.96, 2.33), (48.4, -1.0, 2.35), (56.8, -.44, 1.2), (57.4, -.40, 1.15), (58.3, -.38, 1.08), (59, -.45, 1.02), (60, -.66, .94),
                     (61, -.80, .88), (62, -.88, .84), (63, -.86, .82), (64, -.76, .82), (65, -.68, .83), (66, -.58, .84), (67.5, -.46, .84), (69, -.38, .84), (70.5, -.32, .84), (74, -.28, .84)])
#   au coin haut la levre quitte le bord du verre et coupe le coin en biais : (abscisse normalisee, u, a, D), points 3D obtenus par triangulation des deux vues de face [M]
COIN_PB = np.array([(48.2, -21.42, -124.98, 2.35), (49.0, -20.95, -125.55, 2.27), (49.9, -20.5, -126.0, 2.17), (50.7, -20.1, -126.4, 2.07), (51.5, -19.7, -126.75, 1.97), (52.2, -19.3, -127.1, 1.91), (52.9, -18.85, -127.48, 1.88), (53.6, -18.4, -127.76, 1.84), (54.2, -18.0, -127.82, 1.76), (54.8, -17.6, -127.62, 1.63), (55.4, -17.2, -127.27, 1.48),
                    (56.1, -16.7, -126.85, 1.35), (56.8, -16.15, -126.37, 1.23)])

#   bavette noire du bas : du bord du verre jusque sous le dessus de la casquette, pour que ni la planche ni le plancher ne se voient entre les deux : (abscisse normalisee, x, y, a), points pris .3 in en dedans du bord de CABINE_CASQUETTE et .08 in sous son dessus
BAVETTE = np.array([(-4.8, 2.07, 18.95, -97.83), (-2, 3.19, 18.96, -97.96), (1, 6.18, 18.79, -98.05), (4, 9.1, 18.45, -98.14), (7, 11.94, 17.99, -98.24), (9, 13.75, 17.6, -98.33), (11, 15.41, 17.24, -98.61), (13, 16.9, 16.92, -99.17), (15, 18.3, 16.65, -100.04), (17, 19.56, 16.43, -101.12), (19, 20.73, 16.22, -102.34),
                    (21, 21.25, 16.28, -104.12), (22, 21.51, 16.3, -105.01), (23, 21.8, 16.29, -105.77), (24, 21.9, 16.36, -106.6), (25, 21.95, 16.46, -107.5), (26, 21.78, 16.7, -108.25), (27, 21.73, 16.78, -108.65), (28, 21.72, 16.82, -109.1), (29, 21.78, 16.92, -109.7), (29.6, 21.84, 16.97, -110.05), (30.4, 21.78, 16.75, -110.7), (31.2, 21.74, 16.4, -111.45), (32.3, 21.74, 16.15, -112.3), (34.4, 21.2, 16.5, -114.2)])


def sous_peau(X):
    """points (x, y, a) a quelques pouces sous la peau -> (u, a) du pied de la normale et hauteur d : le pied est approche par retouches, de_points seul se trompe loin de la peau"""
    Q = X = np.asarray(X, float)
    for _ in range(14): P = K0.de_points(Q); N = K0.normale(P); d = ((X - K0.point(P)) * N).sum(1); Q = X - d[:, None] * N
    return P, d


def cadre_pb(U, P, LU, W, norme):
    """encadrement interieur d'une seule piece autour des deux glaces, du verre vers la cabine : tranche grise, filet noir, arete claire arrondie, tablette claire jusqu'a la levre, puis fond pose sur la garniture. Bas noir, prolonge en bavette jusque sous la casquette [M] photo de face du 960"""
    m = norme(LU); a, b = float(np.interp(48.0, m, LU)), float(np.interp(58.2, m, LU)); H = np.r_[leger(K0, U[m < 26.0], .09, 5.5, False), leger(K0, U[(m > 26.8) & (m < 29.6)], .045, 3.6, False, plan=.006), leger(K0, U[(m > 29.6) & (LU < a - .3)], .045, 3.6, False, plan=.006)[1:], sur(U, LU, np.interp([48.2, 49, 49.9, 50.6, 51.2, 51.8, 52.4, 53, 53.5, 54, 54.5, 55, 55.6, 56.3, 57.2, 58.2], m, LU)), sur(U, LU, np.interp([59.1, 60, 60.9, 61.8, 62.9, 64.1, 65.6, 67.4], m, LU)), leger(K0, U[m > 69.3], .045, 3.6, False)]      # coin haut et renflement du bandeau serres
    H = np.r_[[[0.0, H[0, 1]]], H, [[0.0, H[-1, 1]]]]; B = T.direct(np.r_[H, H[::-1][1:-1] * [-1, 1]]); n = len(B); mi = np.where(B[:, :1] > 0, [[-1, 1]], [[1, 1]]); i = np.linalg.norm((B * mi)[:, None] - U[None], axis=2).argmin(1); s = m[i]; M = np.array([-1, 1])
    eL, dL = np.interp(m, LEVRE_PB[:, 0], LEVRE_PB[:, 1]), np.interp(s, LEVRE_PB[:, 0], LEVRE_PB[:, 2]); e_ = lambda g: U[g] + eL[g][:, None] * W[g]; hb, co, hh = prolonge(e_(np.nonzero(m <= 26)[0]))[1:], prolonge(e_(np.nonzero((m >= 28) & (m <= 48.3))[0])), prolonge(e_(np.nonzero(m >= 57.4)[0]))[:-1]; lig = [hb, hb * M, co, co * M, hh, hh * M, np.array([hb[0], hb[0] * M]), np.array([hh[-1], hh[-1] * M])]      # trois levres prolongees, coupees l'une par l'autre, puis coins fondus
    ce = np.array([0.0, -111.0]); t = np.linspace(0, 2 * math.pi, 721)[:-1]; lev, _ = vers(ce, ce + np.stack([np.cos(t), np.sin(t)], 1), lig); lev = lisse_boucle(lev, .45); Lv, _ = vers(ce, B, [np.r_[lev, lev[:1]]]); w = T._dehors(B); g = B - Lv; g /= np.maximum(np.linalg.norm(g, axis=1, keepdims=True), 1e-6)
    p0 = vers(ce, sur(U, LU, np.interp([48.1], m, LU)), [np.r_[lev, lev[:1]]])[0] - COIN_PB[:1, 1:3]      # raccord du biais a la levre courante, qui suit le contour du verre : l'ecart du bout avant s'efface en 7 in, sans cran
    c_ = (s > 48.1) & (s < 57); Lv[c_] = (np.stack([np.interp(s[c_], COIN_PB[:, 0], COIN_PB[:, k]) for k in (1, 2)], 1) + p0 * np.clip((55.1 - s[c_]) / 7, 0, 1)[:, None]) * mi[c_]; dL[c_] = np.interp(s[c_], COIN_PB[:, 0], COIN_PB[:, 3]); g[c_] = w[c_]
    c_ = s >= 57; Lv[c_] = (B + np.interp(s, LEVRE_PB[:, 0], LEVRE_PB[:, 1])[:, None] * w)[c_]; g[c_] = w[c_]      # bandeau du haut : la levre se compte depuis le bord du verre ; le rayon tire du centre la manquait de 1 a 3 in pres du coin, ou les levres prolongees ne se coupent pas
    rampe = lambda v: v * v * (3 - 2 * v); cote = rampe(np.clip((s - 26.8) / 1.0, 0, 1) * np.clip((57.5 - s) / 7.0, 0, 1)); f = np.clip((s - 58.2) / 1.6, 0, 1); co_ = np.exp(-((s - 52.3) / 1.6) ** 2); ht = rampe(np.clip((s - 56.6) / 1.6, 0, 1))[:, None]      # f, ht : bande du haut, moins profonde ; co_ : arete claire coupee en rond au coin
    pr = lambda e: B + np.broadcast_to(np.asarray(e, float), n)[:, None] * w; z = lambda a, b: a + (b - a) * f; R = [pr(-.015), pr(-.045 - .255 * co_), pr(-.09 - .25 * co_), pr(-.11 - .30 * co_), pr(-.21 - .34 * co_), Lv, Lv + .04 * g, np.where((s < 27)[:, None], pr(.25), (1 - ht) * (Lv + (.62 - .20 * cote)[:, None] * g) + ht * pr(.45)), pr(1.05), pr(1.15)]
    D = [np.where(np.abs(B[:, 0]) < 3.0, -.14, -.062), z(-.46, -.26), z(-.55, -.31), z(-.59, -.34), z(-.74, -.46), -dL + .16 + .12 * cote, -dL, -2.45 - .27 * cote, -2.76 - .15 * f, -2.60 - .12 * f]          # en haut, la collerette passe franchement sous le bord du plafond
    zo = (s > 48.6) & (s < 54.8); av = (s > 47.95) & (s < 48.6); ta = np.clip((54.6 - s) / 1.8, .04, 1)      # coin haut : la tranche passe sous la glace par une tablette grise, puis le filet noir finit en pointe ; rien n'entre dans le verre
    for q, r, d in ((1, -.045, -.50), (2, -.045 - .255 * co_, -.515), (3, -.045 - .255 * co_ - .045 * ta, -.515 - .06 * ta)): R[q], D[q] = np.where(zo[:, None], pr(r), R[q]), np.where(zo, d, D[q])
    R[3], D[3] = np.where(av[:, None], pr(-.096), R[3]), np.where(av, -.558, D[3])      # l'arete se referme juste avant : le filet passe d'un rang a l'autre sans surepaisseur
    bv = s < 35.0; X = np.stack([np.interp(s[bv], BAVETTE[:, 0], BAVETTE[:, k]) for k in (1, 2, 3)], 1); X[:, 0] *= np.where(np.abs(B[bv, 0]) < .01, 0, -np.sign(B[bv, 0]))      # la carte K0 a u < 0 a gauche (x > 0)
    k = rampe(np.clip((s - 29.2) / 1.2, 0, 1)) * bv; R[6], D[6] = R[6] + k[:, None] * (R[7] - R[6]), D[6] + k * (D[7] - D[6]); R[7], D[7] = R[7].copy(), D[7].copy(); R[7][bv], D[7][bv] = sous_peau(X)      # la bande claire descend jusqu'a la joue de la casquette, dont la bavette affleure le bord avant (a = -110), puis s'effile vers le coin [P] 960 et 980

    def fin(i, q):
        z = .5 * (s[i] + s[(i + 1) % n]); c0, c1 = zo[i], zo[(i + 1) % n]
        if q in (1, 2) and (c0 or c1) and z < 54.4: return NOIR if q == 2 or not (c0 and c1) else "cadre_porte_gris"      # coin haut
        if q in (6, 7) and max(s[i], s[(i + 1) % n]) < 35.0: return "noir_mat" if q == 6 else NOIR                    # dessus de la bavette, de la teinte de la casquette, et son dessous
        if z < 26.8 or (q == 1 and not 54.4 < z < 59.6) or (q == 6 and z > 56.5): return NOIR                       # dessous du bandeau du haut, tourne vers l'avant : dans l'ombre sur les photos, invisible du poste
        if q == 0 and (z < 54.4 or 59.6 < z < 66.2): return "cadre_porte_gris"                                       # tranche : claire sur les trois photos (960, 980, N330KT), pas sombre
        return CREME                                       # une seule teinte au coin : le gris qu on y voit sur les photos est une ombre
    return couronne(K0, np.stack(R, 1), np.stack(D, 1), fin)


def montant_pb(ab, ah, xm):
    """habillage interieur du montant : tranche noire de la peau (son dos vert se voyait du siege pilote) jusqu'a .56 in, puis flancs clairs plus larges que la bande exterieure : demi-largeur de 2,0 in en bas a 2,3 in en haut, a une profondeur de 2,2 a 2,6 in [M] ; le bout haut entre dans le bandeau de l'encadrement"""
    a = np.r_[np.linspace(ab + .25, ah - .30, 9), ah - 1.0]; w = xm(np.clip(a, ah + .4, ab - .4)); E = np.interp(-a, [98, 122], [2.0, 2.3]) - w; D = np.interp(-a, [98, 105, 113], [2.2, 2.45, 2.6]); D[-1] -= .28; R, H = [], []
    for e, d in ((w - .06, np.where(np.arange(len(a)) > len(a) - 4, -.11, -.075)), (w + .10, 0 * a - .262), (w + .14, 0 * a - .56), (w + .17, 0 * a - .62), (w + E, -D + .26), (w + E - .05, -D), (w + E - .32, -D - .13)): R.append(e); H.append(d)
    R = np.stack(R + [-r for r in R[::-1]], 1); H = np.stack(H + H[::-1], 1); return couronne(K0, np.stack([np.roll(R, -2, 1), np.repeat(a[:, None], 14, 1)], 2), np.roll(H, -2, 1), [CREME] * 9 + [NOIR, NOIR, CREME, NOIR, NOIR], ferme=False)      # deux premiers points decales : les deux bouts sont clairs ; la tranche noire touche le dos du joint de la glace, plus de lisere vert entre les deux


def degivrage(U, W, LU, P, norme, ab, xb):
    """les barres et le connecteur du haut sont noyes dans la glace feuilletee (d -.47 a -.02), le reste est derriere : rien ne la traverse a moitie. borniers pales pres du montant avec leur boucle de fil, barre claire au bord bas jusqu'a |x| = 14,4, barre au bord haut et son connecteur, fils vers la casquette [M]"""
    p = Piece(); mi = len(P) // 2; ib = lambda x: int(np.abs(P[:mi, 0] - x).argmin()); m = norme(LU); ih = lambda s: int(np.abs(m - s).argmin()); x0, x1 = xb + .38, xb + 3.60; bo = K0.dessus(X.rect(x1 - x0, 2.10, .12, (x0 + x1) / 2, ab - 1.15, 90)); barre = [(-.31, -.37), (.31, -.37), (.27, -.43), (-.27, -.43)]; barh = [(-.19, -.16), (.19, -.16), (.17, -.22), (-.17, -.22)]
    q0 = U - .31 * W; bloc_ = lambda s0, l, e, h: (lambda i: np.array([U[i] + np.array([W[i][1], -W[i][0]]) * x + W[i] * (y + e) for x, y in ((-l / 2, -h / 2), (l / 2, -h / 2), (l / 2, h / 2), (-l / 2, h / 2))]))(ih(s0)); con, con2, con3 = bloc_(60.25, 1.9, -.49, .72), bloc_(60.1, .84, -.62, 1.05), bloc_(64.9, .80, -.78, .55)
    for c in (1, -1):
        g = np.array([c, 1]); p = p + plaque(K0, bo * g, -.98, -.60, .06, "plastique_blanc") + plaque(K0, con * g, -.34, -.22, .04, CREME) + plaque(K0, con2 * g, -.72, -.60, .04, "cadre_porte_gris") + plaque(K0, con3 * g, -.92, -.78, .04, "cadre_porte_gris")
        p = p + anneau(K0, leger(K0, (U - .74 * W)[ib(x1 - .1):ib(14.4)] * g, .02, 3.4, False), barre, "plastique_blanc", ferme=False) + anneau(K0, leger(K0, q0[ih(61.6):ih(66.4)] * g, .02, 3.4, False), barh, "cadre_porte_gris", ferme=False)
        z = K0.point(K0.dessus([(xb + 1.22, ab - .62), (xb + .92, ab - .66), (xb + .80, ab - .98), (xb + .92, ab - 1.30), (xb + 1.22, ab - 1.34)]) * g, -.565); p = p + X.cable(list(z), .045, 5, "gaine_noire", pas=.7)
        z = K0.point(K0.dessus([(xb + .9, ab - 1.0), (xb + 2.9, ab - 1.0)]) * g, -.95)
        for f, y in enumerate(z): p = p + X.cable([y, y + [c * .1, -.35, -.35], y + [c * .3, -1.4, -.9 - .3 * f]], .05, 5, "gaine_noire", pas=2.0)
    return p


# ================================================================== glaces laterales
def aerateur(K, C, cote):
    """piece noire du coin avant bas des glaces laterales (sortie de desembuage), derriere le verre, avec ses deux vis claires [P]. Pilote : toute la pointe avant ; droite : le coin bas seulement [M]"""
    D = T.serre(T.decale(T.direct(C), -.20), .3, .3); P = K.point(D)
    if cote > 0:
        L = lambda a0, a1, bas: D[(D[:, 1] > a0) & (D[:, 1] < a1) & ((P[:, 1] < 13) == bas)]; b, d = L(-120.6, -119.8, True).mean(0), L(-119.3, -118.5, False).mean(0); g = d - b; n = np.array([g[1], -g[0]]); n = n if n[1] > 0 else -n; q = coupe(D, b, n); f = g / np.linalg.norm(g); n = n / np.linalg.norm(n)
    else:
        b, d = np.array([0.0, -118.7]), np.array([2.4, -119.7]); g = d - b; f = g / np.linalg.norm(g); n = np.array([g[1], -g[0]]); n = n if n[1] > 0 else -n; n = n / np.linalg.norm(n); q = coupe(coupe(D, b, n), np.array([-1.2, 0]), (1, 0))
    p = plaque(K, leger(K, T.arrondi(q, .06, .06) if len(q) < 8 else q, .03, 1.6), -.86, -.60, .05, "plastique_noir"); ce = q.mean(0); Z = np.array([(1.0, -117.5), (1.0, -119.1)]) if cote > 0 else np.array([ce + f * .55 - n * .45, ce - f * .55 - n * .45])
    if cote > 0: Z = K.de_theta(np.stack([T.tour(T.Carte(70).theta(Z[:, 0], Z[:, 1])), Z[:, 1]], 1))
    return p + somme([revolution([(-.02, 0), (-.02, .15), (.03, .15), (.055, .11), (.055, 0)], 12, "plastique_blanc").T(M) for M in T.reperes(K, Z, -.60)])


#   encadrement de la glace de droite : tranche grise, levre claire a d -.50 qui mord sur la glace de .60 in a l'arriere, .40 en bas, .25 en haut et devant [M] N961PG, puis embrasure : le fond a deux stations (cas general, bord bas)
FOND_DROITE, FOND_DROITE_BAS = [(.28, -1.55), (.62, -2.22), (.80, -2.46), (.98, -2.57)], [(-.10, -1.30), (.38, -2.10), (.62, -2.41), (.90, -2.565)]
E_DROITE = 1.18                                     # bord commun de l'embrasure et du trou de la garniture : l'embrasure s'y arrondit sans collerette ni marche [P] hls_vyb
HAUT_DROITE = .9                                    # le haut de l'encadrement de la glace droite monte de ,9 le long de la paroi [M] F-HAHF, N330KT, N961PG ; la garniture de la cabine le suit


def bord_droite(k, c):
    """stations de l'embrasure de la glace droite : contour, vecteurs vers le dehors, normales dans H, relevement du haut (fondu dans les coins). Les memes points servent au trou de la garniture"""
    b = leger(k, courbe(c), .010, 2.4, plan=.012); W = T._dehors(b); N = (k.point(b + .3 * W) - k.point(b)) / .3; h = np.clip((N[:, 1] - .20) / .5, 0, 1); return b, W, N, HAUT_DROITE * h * h * (3 - 2 * h)


def trou_droite(carte, bord=.03):
    """trou a percer dans la garniture du poste autour de la glace droite, dans la carte de cette garniture : apres l'arrondi de bord de la tole, sa face vue s'arrete point pour point sur le bord de l'embrasure (cadre_droite)"""
    k, c = contour("vitre_droite"); b, W, _, h = bord_droite(k, c); R = b + (E_DROITE + h)[:, None] * W; return T.decale(T.direct(carte.de_theta(np.stack([T.tour(k.theta(R[:, 0], R[:, 1])), R[:, 1]], 1))), -bord)


def cadre_droite(k, c):
    b, W, N, h = bord_droite(k, c); bas = np.clip((-N[:, 1] - .45) / .3, 0, 1); lev = .35 + .25 * np.clip(-N[:, 2], 0, 1) + .05 * bas - .13 * np.clip(N[:, 1], 0, 1); un = np.ones(len(b)); w = bas[:, None, None]
    tete = np.stack([np.stack([-.015 * un, -.022 * un], 1), np.stack([-.060 * un, -.37 * un], 1), np.stack([-lev, -.50 * un], 1)], 1); suite = np.broadcast_to(np.array([(E_DROITE, -F.GARNI), (E_DROITE - .09, -F.GARNI + .13), (.80, -2.10), (.50, -1.45)]), (len(b), 4, 2))          # le dos suit la face a distance : en une seule bande, il se vrillait et ressortait devant elle
    r = np.concatenate([tete, (1 - w) * np.array(FOND_DROITE) + w * np.array(FOND_DROITE_BAS), suite], 1); r[:, 3:, 0] += h[:, None]; return anneau(k, b, r, [GRIS] + [CREME] * 10)


def cadre_pilote(k, c):
    """encadrement interieur de la glace pilote : la tranche noire du joint descend a .37 in (profondeur apparente), puis une tablette claire va d'une arete a une levre qui mord sur la glace : 1,5 in a 1,1 in de profondeur a l'arriere, .8 devant, .3 a .4 a .65 in de profondeur en haut, en bas et le long de la diagonale [M] N330KT, F-HAHF ; puis embrasure evasee ; collerette arretee a e = 1,02 : le pene arriere de la porte bascule juste derriere"""
    V = k.flanc(np.array(F._PAN["vitre_pilote"][2], float), 1); ce = V.mean(0); E = [.39, .35, 1.5, .28, .8]; R = [1.6, 4.6, 3.2, 2.0, 1.5]; n = len(V); dr = []
    for i in range(n): p, q = V[i], V[(i + 1) % n]; t = (q - p) / np.linalg.norm(q - p); w = np.array([t[1], -t[0]]); w = w if w @ (ce - p) > 0 else -w; dr.append((p + E[i] * w, t))
    co = []
    for i in range(n): (p, t), (q, r) = dr[i - 1], dr[i]; s = np.linalg.solve(np.stack([t, -r], 1), q - p); co.append(p + s[0] * t)
    lev = T.arrondi(co, R, .3); lig = [np.r_[lev, lev[:1]]]; b = leger(k, c, .035, 3.8); mi = lambda x: .5 * (x + np.roll(x, -1, 0))
    for _ in range(3): m = mi(b); g = np.nonzero(np.linalg.norm(vers(ce, m, lig)[0] - mi(vers(ce, b, lig)[0]), axis=1) > .05)[0]; b = np.insert(b, g + 1, m[g], axis=0)      # points ajoutes la ou la levre tourne plus vite que le bord
    L, _ = vers(ce, b, lig); g = b - L; g /= np.maximum(np.linalg.norm(g, axis=1, keepdims=True), 1e-6); W = T._dehors(b); pr = lambda e: b + e * W
    q = np.clip((k.point(b + .3 * W)[:, 2] - k.point(b)[:, 2]) / .3 / .25 - 2.7, 0, 1); P_ = np.maximum(np.interp(np.abs(T.distance(L, c)), [.38, 1.45], [.65, 1.12]), .65 + .47 * q * q * (3 - 2 * q)); un = np.ones(len(b))      # profondeur de la levre : elle suit la largeur de la tablette ; pointe avant : passe derriere la piece noire
    X_ = [(pr(-.04), -.33 * un), (pr(-.17), -.39 * un), (L, -P_), (L + .05 * g, -P_ - .16), (pr(.70), -2.64 * un)] + [(pr(e - .13), d * un) for e, d in FOND]; return couronne(k, np.stack([x for x, _ in X_], 1), np.stack([d for _, d in X_], 1), CREME)


def laterale(L, nom, base, lib, os_, atl, ecl, joint, cadre, ref):
    k, c = F.contour(nom) if atl == "D" else contour(nom); L.append(dict(p=reunit(base, [verre(k, leger(k, T.decale(c, E_LAT), .010, 2.8), -.36, -.02, (2.6, 3.0), 0, "vitre")]), nom=base, os_=os_, libelle=lib, ref="[M] [R]", eclate=ecl, atlas="V")); e = np.array(ecl, float); C = "D" if atl == "D" else "C"
    b = leger(k, courbe(c), .014, 3.6, plan=.006); L.append(dict(p=coque(filet_net(k, b, levre(k, b, joint, "porte" if atl == "D" else "peau"), (0, 1), "joint_lisse"), base + "_JOINT"), nom=base + "_JOINT", os_=os_, libelle="Joint noir de la glace, affleurant entre le verre et la tôle", ref="[M] [P]", eclate=tuple(e * .6), atlas="R", ouvert=1, part1=.6))
    L.append(dict(p=cadre(k, c), nom=base + "_CADRE_INT", os_=os_, libelle="Encadrement intérieur de la glace : embrasure évasée claire, sa collerette recouvre la garniture", ref=ref, eclate=tuple(-e * .45), atlas=C, densite=.8))
    L.append(dict(p=aerateur(k, c, F.cote(nom)), nom=base + "_AERATEUR", os_=os_, libelle="Sortie d'air noire du coin avant : elle désembue la glace", ref="[P] forme, rôle [E]", eclate=tuple(-e * .25), atlas=C))
    return k, c


def laterales(L):
    k, c = laterale(L, "vitre_droite", "VITRE_DROITE", "Glace latérale droite du poste de pilotage", "FUSELAGE", "A", (-16, 3, 0), JOINT_DROITE, cadre_droite, "[M] entonnoir relevé sur N961PG, fond [E]")
    LD = T.longueur(T.serre(c, .2, .2)); base = T.serre(c, .2, .2); W = T._dehors(base); s = np.r_[2.72 + 1.90 * np.arange(11), 23.3, 25.2, 27.12, 28.1, 30.14, 32.2, 34.2]; s0 = _origine_droite(k, base, LD); r1 = T.au_long(base, s0 + s) + .5 * np.stack([np.interp((s0 + s) % LD[-1], LD, np.r_[W[:, i], W[:1, i]]) for i in (0, 1)], 1)
    haut = np.stack([[-18.3, -18.15, -17.98, -17.88, -17.71, -17.58, -17.42, -17.26, -17.08], [-132.3, -134.3, -135.89, -136.98, -138.97, -140.98, -143.06, -144.89, -146.7]], 1); ar1 = np.stack([[-15.5, -13.47, -11.48, -9.6, -7.75, -5.95, -4.2, -2.5, -.82], [-144.93, -145.54, -145.47, -145.41, -145.37, -145.32, -145.27, -145.24, -145.22]], 1); ar2 = np.stack([-15.65 + 1.82 * np.arange(8), np.full(8, -146.7)], 1)
    pv = pose("peau"); pv.vis(k.point(np.r_[r1, haut, ar1, ar2]), "vis_peinte_4"); L.append(dict(p=pv.objet("VITRE_DROITE_VIS"), nom="VITRE_DROITE_VIS", os_="FUSELAGE", libelle="Vis du cadre de la glace latérale droite, noyées sous la peinture : une rangée devant, deux en haut et à l'arrière", ref="[M] N961PG", eclate=(-20, 4, 0), atlas="H", niv=1, ouvert=1))
    k, c = laterale(L, "vitre_pilote", "VITRE_PILOTE", "Glace de la porte pilote", "PORTE_PILOTE", "D", (16, 3, 0), JOINT_PILOTE, cadre_pilote, "[M] lèvre relevée par parallaxe sur N330KT, fond [E]")
    P = T.le_long(T.serre(c, .3, .3), PAS, .45); pv = pose("porte"); pv.vis(k.point(P), "vis_peinte_4"); L.append(dict(p=pv.objet("VITRE_PILOTE_VIS"), nom="VITRE_PILOTE_VIS", os_="PORTE_PILOTE", libelle="Petites vis noyées sous la peinture tout autour de la glace de la porte pilote", ref="[M] N330KT, F-HAHF", eclate=(20, 4, 0), atlas="H", niv=1, ouvert=1))


def _origine_droite(k, base, L):
    """abscisse du point du contour de la glace droite d'ou les vis ont ete relevees : le premier point du contour commun (coin avant)"""
    q = F.contour("vitre_droite")[1][0]; return float(L[int(np.linalg.norm(base - q, axis=1).argmin())])


# ================================================================== hublots
#   Dehors : filet clair, tranche grise sous la glace, second filet clair (FILET_H, TRANCHE_H, LEVRE_H) [M] N330KT, N961PG ; au-dela, un bord noir : du dehors on ne voit que lui. Dedans : quatre gradins clairs a travers la vitre teintee,
#   la vitre bordee d'un filet noir et d'un jonc, la commande de teinte en relief, puis une embrasure lisse et claire qui remonte a la garniture [M] EB237652 (F-HAHF), N960MR, [P] Daher
GRADINS = [(-.228, -.510), (-.330, -.640), (-.165, -.700), (-.125, -.865), (.010, -.905), (.17, -1.06)]      # bord noir vu du dehors, puis marche blanche, contremarche grise, marche blanche et bourrelet gris arrondi, de la glace exterieure au dos de la vitre teintee [P] N960MR 08, Daher 18, guide 22 et 23
D_TEINTE = -1.15                                  # face de la vitre teintee, cote cabine : 37 mm derriere la garniture [M] pied des commandes de R2, R3 et R4 retrouve a d -.9 a -1.45 sur trois photos calees de N960MR (ecart des rayons : 1 mm)
D_PAVE = D_TEINTE - .10                           # face de la commande de teinte, en relief devant la vitre : 25 mm plus pres du verre que dans la 0.7.0
#   L'embrasure est de niveau, pas suivant la normale a la peau : a cette profondeur la vitre teintee est .4 in plus haut et .2 in plus en arriere (.4 dans la porte) que la glace exterieure projetee suivant la normale ; son bord retombe a 5 mm pres sur F-HAHF 652 et sur N960MR (quatre photos calees)
MONTE, RECUL = .40, {"": -.20, "F3": -.40}
#   Bord de l'embrasure sur la garniture, au-dela du bord de la vitre teintee : haut, bas, avant, arriere [M] N960MR, F-HAHF, a +-.2 in. En haut une arete vive et de niveau, qui file un peu au-dela des coins ; ailleurs un conge large
OUV_GARNI = {"": (1.35, 1.20, 1.10, 1.20), "F2": (1.35, 1.20, 1.10, 1.05), "R4": (1.35, 1.20, 1.10, 1.00)}; R_OUV = (1.8, 3.4)      # rayons des coins hauts et bas
CONGE = ([(0, 0), (.20, .42), (.55, .83), (1, 1)], [(0, 0), (.45, .465), (.925, .95), (1, 1)])      # sections (part de la largeur, part de la profondeur) : conge doux ; soffite du haut, plat puis arrondi serre de 3 mm
E_CONGE, D_CONGE = .10, D_TEINTE - .10            # depart du conge, sous le jonc
JONC_H = [(-.090, -.004), (-.006, -.042), (.050, -.136), (.124, -.108)]              # (ecart au bord de la vitre, saillie) : filet noir de 2 mm pose sur la vitre, puis jonc metallique de 3 mm


def tour_hublot(nom):
    """(carte, contour) du bord exterieur d'un hublot : les points du contour commun (corde a moins de .005 in), les memes que ceux du trou de la peau"""
    k, c = F.contour(nom); return k, T.serre(T.propre(T.direct(c)), 3.8, 5.0)


_BORDS = {}


def _bords(nom):
    """(carte, bord de la vitre teintee, bord de l'embrasure sur la garniture, decalage de niveau, bord de la vitre en points serres) : un point de l'un pour un point de l'autre"""
    if nom in _BORDS: return _BORDS[nom]
    k, c = F.contour(nom); m = c.mean(0); y = k.point(np.array([m, m + [.5, 0]]), D_TEINTE)[:, 1]; v = np.array([.5 * MONTE / (y[1] - y[0]), RECUL.get(nom, RECUL[""])]); D = T.direct(courbe(T.direct(c), .12)); n = len(D); e0, e1 = D - np.roll(D, 1, 0), np.roll(D, -1, 0) - D; an = np.arctan2(e0[:, 0] * e1[:, 1] - e0[:, 1] * e1[:, 0], (e0 * e1).sum(1)); l = .5 * (np.linalg.norm(e0, axis=1) + np.linalg.norm(e1, axis=1))
    f = np.ones(7) / 7; kap = np.convolve(np.r_[an[-3:], an, an[:3]], f, "valid") / np.convolve(np.r_[l[-3:], l, l[:3]], f, "valid"); co = kap > .15; i0 = int(np.nonzero(co & ~np.roll(co, 1))[0][0]); D, co, an, l = (np.roll(x, -i0, 0) for x in (D, co, an, l)); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(D, axis=0), axis=1))]      # commence au debut d'un coin
    b = np.r_[0, np.nonzero(co[1:] != co[:-1])[0] + 1, n]; W = T._dehors(D); s = F.cote(nom); h, ba, av, ar = OUV_GARNI.get(nom, OUV_GARNI[""]); Y = s * D[:, 0]; y0, y1, x0, x1 = Y.min() - ba, Y.max() + h, D[:, 1].min() - ar, D[:, 1].max() + av; R = np.empty_like(D); A = []      # Y vers le haut
    if len(b) != 9: raise ValueError("%s : %d coins" % (nom, (len(b) - 1) // 2))
    axe = lambda w: (np.sign(w[1]), 0.0) if abs(w[1]) > abs(w[0]) else (0.0, np.sign(s * w[0]))
    for q in range(4):                                                              # les coins, a meme direction de normale
        i, j = b[2 * q], b[2 * q + 1]; w = W[(i + j) // 2]; sy, sx = np.sign(s * w[0]), np.sign(w[1]); r = R_OUV[0 if sy > 0 else 1]; cx, cy = (x1 if sx > 0 else x0) - sx * r, (y1 if sy > 0 else y0) - sy * r; (u0, v0), (u1, v1) = axe(W[i]), axe(W[j - 1]); a0 = np.arctan2(v0, u0); d = (np.arctan2(v1, u1) - a0 + np.pi) % (2 * np.pi) - np.pi; t = np.cumsum(an[i:j]); g = a0 + d * (t - t[0]) / (t[-1] - t[0]); R[i:j] = np.stack([s * (cy + r * np.sin(g)), cx + r * np.cos(g)], 1); A.append((R[i].copy(), R[j - 1].copy()))
    for q in range(4):                                                              # les cotes : meme fraction de la longueur
        i, j = b[2 * q + 1], b[2 * q + 2]; p, z = A[q][1], A[(q + 1) % 4][0]; l0, l1 = L[i - 1], (L[j] if j < n else L[-1] + np.linalg.norm(D[0] - D[-1])); t = (L[i:j] - l0) / (l1 - l0); R[i:j] = p + t[:, None] * (z - p)
    C = leger(k, D, .013, 4.6, plan=.013); I = np.linalg.norm(C[:, None] - D[None], axis=2).argmin(1); _BORDS[nom] = (k, D[I] + v, R[I] + v, v, D + v); return _BORDS[nom]


def bord_interieur(nom):
    """(carte, contour) du bord de la vitre teintee, de niveau avec la glace exterieure"""
    return _bords(nom)[:2]


def trou_garniture(carte, nom, b=.03):
    """trou a percer dans une garniture autour d'un hublot, dans la carte de cette garniture : apres l'arrondi de bord b de la tole, sa face vue s'arrete point pour point sur le bord de l'embrasure (cadre_hublot). `cabine_parois` : b = 0 ; `porte_cabine` : trou de la liste `petits` de coussin, b = .045 ; garniture de l'issue : b = .04"""
    k, _, R = _bords(nom)[:3]; Q = T.direct(carte.de_theta(np.stack([T.tour(k.theta(R[:, 0], R[:, 1])), R[:, 1]], 1))); return T.decale(Q, -b) if b else Q


def nappe_boucle(P, N, L, H, fins):
    """bandes de quadrangles entre des boucles de points P (rangs, n, 3), normales N donnees par bande et par coin : (rangs - 1, 2, n, 3). L : abscisses le long de la boucle (n + 1), H : abscisses en travers"""
    r, n = P.shape[:2]; Fa, NN, U, M = [], [], [], []; j = (np.arange(n) + 1) % n
    for q in range(r - 1):
        g = np.cross(P[q][j] - P[q], P[q + 1] - P[q]); s = float((g * N[q, 0]).sum()) > 0
        for i in range(n):
            l = int(j[i]); f = [(q * n + i, N[q, 0, i], (L[i], H[q])), (q * n + l, N[q, 0, l], (L[i + 1], H[q])), (q * n + n + l, N[q, 1, l], (L[i + 1], H[q + 1])), (q * n + n + i, N[q, 1, i], (L[i], H[q + 1]))]; f = f if s else f[::-1]
            Fa.append(tuple(x[0] for x in f)); NN += [x[1] for x in f]; U += [x[2] for x in f]; M.append(fins[q])
    return P.reshape(-1, 3), Fa, np.array(NN), np.array(U, float), M


def facettes(p, garde=None):
    """solide a faces planes (Piece) -> sommets, faces, normales et UV par coin, finitions ; faces tournees vers le dehors. garde : rangs des faces a conserver (les autres sont noyees dans la piece voisine)"""
    V = p.v; n = [sum(np.cross(V[f[i]] - V[f[0]], V[f[i + 1]] - V[f[0]]) for i in range(1, len(f) - 1)) for f in p.f]; s = sum(float(a @ (V[f[0]] - V[0])) for a, f in zip(n, p.f)) > 0; F_ = [f if s else f[::-1] for f in p.f]
    g = range(len(F_)) if garde is None else garde; return V, [F_[i] for i in g], np.array([(n[i] if s else -n[i]) for i in g for _ in F_[i]]), np.array([c for i in g for c in (p.uv[i] if s else p.uv[i][::-1])], float), [p.m[i] for i in g]


def reunit(nom, G):
    """objet Blender d'une liste de morceaux (sommets, faces, normales, UV, finitions), sans les sommets inutilises"""
    Fa, VV, o = [], [], 0
    for g in G: V, Fg = utiles(g[0], g[1]); Fa += [tuple(i + o for i in f) for f in Fg]; VV.append(V); o += len(V)
    return T._objet(nom, np.concatenate(VV), Fa, np.concatenate([g[2] for g in G]), np.concatenate([g[3] for g in G]), [m for g in G for m in g[4]])


def utiles(V, Fa):
    """sommets employes par les faces, et faces renumerotees"""
    u = np.unique([i for f in Fa for i in f]); r = np.zeros(len(V), int); r[u] = np.arange(len(u)); return np.asarray(V, float)[u], [tuple(int(r[i]) for i in f) for f in Fa]


def verre(k, C, d0, d1, maille, z, fin="vitre_cabine"):
    """lame de verre : ses deux faces, a normales exactes ; sa tranche, cachee sous le joint ou sous le conge, n'est pas modelisee"""
    P, Tr, _, _ = T.triangule(C, (), maille); A, N = k.point(P), k.normale(P); r = Tr[:, ::-1]
    return np.concatenate([A + d1 * N, A + d0 * N]), Tr.tolist() + (r + len(P)).tolist(), np.concatenate([N[Tr].reshape(-1, 3), -N[r].reshape(-1, 3)]), np.concatenate([P[Tr].reshape(-1, 2) + [z * 300, 0], (P[r] * [-1, 1]).reshape(-1, 2) + [2000 + z * 300, 0]]), [fin] * (2 * len(Tr))


def hublot(nom, base):
    """glace d'un hublot : vitre exterieure bombee, et vitre interieure teintee a opacite reglable, presque au ras de la garniture (dessinee d'abord)"""
    k, c = F.contour(nom); C = bord_interieur(nom)[1]; return reunit(base, [verre(k, leger(k, T.decale(C, .22), .05, 5.0, plan=.035), D_TEINTE, D_TEINTE + .10, (6.0, 6.0), 0), verre(k, leger(k, T.decale(c, -.10), .010, 3.5), -.33, -.030, (1.7, 3.4), 1)])


def cadre_hublot(nom, fond=-F.GARNI):
    """encadrement d'un hublot en nappes : la tranche grise vue de dehors a travers la glace et le bord noir qui la suit ; les quatre gradins clairs derriere la vitre teintee ; le filet noir et le jonc qui bordent la vitre ; l'embrasure claire, profonde de 37 mm, qui rejoint la garniture point pour point a la profondeur fond et avec sa normale ; le corps de la commande de teinte (sa face est posee par `hublots`)"""
    k, c = F.contour(nom); _, C, R, v, Cf = _bords(nom); G = []; un = lambda x: x / np.maximum(np.linalg.norm(x, axis=-1, keepdims=True), 1e-9); cr = CREME if nom in ("F3", "R2") else "zp_lisse"          # F3 et R2 sont entoures par les garnitures de la porte et de l'issue : leur teinte est la leur
    for g, H, fi in ((bord_filet(nom)[1], TRANCHE_H, [GRIS]), (leger(k, courbe(c), .045, 5.0, plan=.014), GRADINS[:2], ["noir_mat"]), (leger(k, c, .045, 5.0, plan=.035), [(-.316, -.645)] + GRADINS[2:], ["zp_gradin", "zp_gradin_gris", "zp_gradin", "zp_gradin_gris"])):
        W = T._dehors(g); m = len(H); e = np.array([np.broadcast_to(q[0], len(g)) for q in H]); d = np.array([q[1] for q in H]); s = np.clip((-.52 - d) / (-.52 - GRADINS[-1][1]), 0, 1)
        P = k.point((g[None] + s[:, None, None] * v + e[..., None] * W[None]).reshape(-1, 2), np.repeat(d, len(g))).reshape(m, -1, 3); q = np.roll(P, -1, 1) - np.roll(P, 1, 1); N = np.array([[np.cross(q[i + z], P[i + 1] - P[i]) for z in (0, 1)] for i in range(m - 1)]); N *= np.sign(((P.mean((0, 1)) - P[-2]) * N[-1, 0]).sum())
        if m == 5: t = un(P[-1] - P[-2]); N = un(N); N[-1] = [.74 * N[-1, 0] - .67 * t, .74 * N[-1, 1] + .67 * t]                                  # le bourrelet parait rond
        G.append(nappe_boucle(P, N, T.longueur(g), 40 * len(G) + np.r_[0, np.cumsum(np.hypot(np.diff(e.mean(1)), np.diff(d)))], fi))
    # filet noir et jonc : contour plus serre que celui de l'embrasure, car il se decoupe sur la lumiere du verre
    g = leger(k, Cf, .0075, 3.4, plan=.0075); W = T._dehors(g); de = -k.normale(g)                                       # de : vers la cabine
    P = np.array([k.point(g + e * W, D_TEINTE + d) for e, d in JONC_H]); la = un(P[3] - P[0] - ((P[3] - P[0]) * de).sum(1, keepdims=True) * de); b = [un(np.cos(a) * de + np.sin(a) * la) for a in np.radians((-26, -70, 2, 62))]; G.append(nappe_boucle(P, np.array([[b[0], b[0]], [b[1], b[2]], [b[2], b[3]]]), T.longueur(g), np.array([500, 500.09, 500.18, 500.27]), ["joint_noir", "alu_brosse", "alu_brosse"])); W = T._dehors(C); L = T.longueur(C); autour = lambda P: np.roll(P, -1, 0) - np.roll(P, 1, 0)
    # embrasure : conge doux en bas et sur les cotes, soffite plat a arete vive en haut
    h = np.clip((F.cote(nom) * W[:, 0] - .35) / .50, 0, 1); h = (h * h * (3 - 2 * h))[:, None]; doux, vif = (np.array(q) for q in CONGE); C0 = C + E_CONGE * W; f = lambda x, z: k.point(C0 + x * (R - C0), D_CONGE + (fond - D_CONGE) * z[:, 0]); X_ = [doux[i, 0] * (1 - h) + vif[i, 0] * h for i in range(4)]; Z_ = [doux[i, 1] * (1 - h) + vif[i, 1] * h for i in range(4)]; P = np.array([f(x, z) for x, z in zip(X_, Z_)]); N = []
    for i, (dx, dz) in enumerate(((.30, 1.0), (.58, 1.0), (1.0, .62))):
        t = np.concatenate([dx * (1 - h) + h, dz * (1 - h) + h], 1); t = .02 * t / np.linalg.norm(t, axis=1, keepdims=True); N.append(np.cross(autour(P[i]), f(X_[i] + t[:, :1], Z_[i] + t[:, 1:]) - f(X_[i] - t[:, :1], Z_[i] - t[:, 1:])))
    N = np.array(N); N *= np.sign((N[2] * -k.normale(R)).sum()); N = np.concatenate([un(N), -k.normale(R)[None]]); G.append(nappe_boucle(P, np.stack([N[:-1], N[1:]], 1), L, 510 + 1.9 * np.array([0, .33, .72, 1.0]), [cr] * 3))
    # dos de la bordure : du dehors, on le voit dans le bord de la vitre teintee
    g = leger(k, C, .05, 5.0, plan=.05); w = T._dehors(g); P = np.array([k.point(g + e * w, D_TEINTE - .003) for e in (-.09, .20)]); q = np.broadcast_to(k.normale(g), P.shape); G.append(nappe_boucle(P, q[None], T.longueur(g), np.array([520, 520.3]), ["gris_boitier"]))
    return G + _corps_pave(nom)


def pave(nom):
    """commande de teinte au bas du hublot : plaque noire brillante en relief, trapeze a coins hauts tres arrondis, 98 mm a la base et 34 mm de haut [M] EB237652, N960MR. Rend (carte, contour, milieu du bord bas, sens du haut)"""
    k, C = bord_interieur(nom); s = 1 if F.cote(nom) > 0 else -1; b = np.array([s * (s * C[:, 0]).min(), .5 * (C[:, 1].min() + C[:, 1].max())]); q = T.arrondi([(1.90, .10), (1.42, 1.36), (-1.42, 1.36), (-1.90, .10)], [.0, .46, .46, .0], .16); return k, np.stack([b[0] + s * q[:, 1], b[1] + q[:, 0]], 1), b, s


def _corps_pave(nom):
    """flancs de la plaque et pied : une equerre arrondie qui s'avance de 8 mm sur le bas de l'embrasure [P] N960MR, page « dimmable windows » de Daher"""
    k, Q, b, s = pave(nom); Q = T.direct(Q); n = len(Q); w = T._dehors(Q); L = T.longueur(Q); P = np.array([k.point(Q, D_PAVE + .015), k.point(Q, D_TEINTE + .002)]); la = k.point(Q + .05 * w) - k.point(Q); la /= np.linalg.norm(la, axis=1, keepdims=True); G = [nappe_boucle(P, np.broadcast_to(la, P.shape)[None], L, np.array([530, 530.1]), ["ecran"])]
    S_ = [(.30, D_PAVE + .004, 0), (.205, D_PAVE - .006, 14), (.150, D_PAVE - .060, 48), (.115, D_PAVE - .250, 78), (.085, D_PAVE - .292, 40), (.020, D_PAVE - .300, 4), (-.075, D_PAVE - .296, 0)]; X_ = np.array([-1.90, 1.90]); V, NN = [], []                          # section du pied : (hauteur, profondeur, angle de la normale vers le haut)
    for y, d, a in S_:
        p = np.stack([np.full(2, b[0] + s * y), b[1] + X_ * (1 - .012 * max(0, y - .1) / .1)], 1); nu = -k.normale(p); up = k.point(p + [s * .05, 0]) - k.point(p); up -= (up * nu).sum(1, keepdims=True) * nu; up /= np.linalg.norm(up, axis=1, keepdims=True); V.append(k.point(p, d)); NN.append(np.cos(np.radians(a)) * nu + np.sin(np.radians(a)) * up)
    V, NN = np.array(V), np.array(NN); m = len(S_); H = np.r_[0, np.cumsum(np.linalg.norm(np.diff(V[:, 0], axis=0), axis=1))]; Fa, No, U = [], [], []
    for i in range(m - 1):
        f = [(2 * i, NN[i, 0], (0, H[i])), (2 * i + 1, NN[i, 1], (3.8, H[i])), (2 * i + 3, NN[i + 1, 1], (3.8, H[i + 1])), (2 * i + 2, NN[i + 1, 0], (0, H[i + 1]))]; q = np.cross(V[i, 1] - V[i, 0], V[i + 1, 1] - V[i, 0]); f = f if q @ (NN[i, 0] + NN[i + 1, 0]) > 0 else f[::-1]; Fa.append(tuple(x[0] for x in f)); No += [x[1] for x in f]; U += [(x[2][0], x[2][1] + 540) for x in f]
    VV = V.reshape(-1, 3); o = len(VV); fd = k.point(np.stack([np.full(2, b[0] - s * .075), b[1] + X_], 1), D_TEINTE); VV = np.concatenate([VV, fd])                              # joues du pied
    for j, sg in ((0, -1), (1, 1)):
        i = [2 * r + j for r in range(1, m)] + [o + j]; ax = (V[0, 1] - V[0, 0]) * sg; ax = ax / np.linalg.norm(ax); q = VV[i]; a = sum(np.cross(q[x] - q[0], q[x + 1] - q[0]) for x in range(1, len(q) - 1)); i = i if a @ ax > 0 else i[::-1]; Fa.append(tuple(i)); No += [ax] * len(i); c0 = VV[i[0]]; U += [(550 + 5 * j + float((VV[x] - c0)[2] * .3 + (VV[x] - c0)[0]), 540 + float((VV[x] - c0)[1])) for x in i]
    return G + [(VV, Fa, np.array(No), np.array(U, float), ["ecran"] * len(Fa))]


def etiquette_pave(nom, piece, k, b, s):
    """signes de la commande : moins, cinq points, plus, et CABIN dans son cadre ; dessines par dessins_fus_cabine_parois.py, poses sur la face en relief"""
    c = F.cote(nom); q = np.array([[b[0] + s * .665, b[1]]]); DECORS.append(dict(nom="teinte_" + nom.lower(), sur=piece, o=tuple(k.point(q, D_PAVE)[0]), n=tuple(-k.normale(q)[0]), x=(0, 0, c), l=2.62, h=.68, plat="mediane", libelle="Commande de teinte du hublot %s : moins, cinq points lumineux, plus, et CABIN pour tous les hublots" % nom, ref="[M] EB237652, [P] Daher"))


def joint_hublot(nom):
    """les deux filets clairs d'un hublot : au ras de la tole, puis au bord de l'encadrement, derriere la glace"""
    k, c = bord_filet(nom); return filet_net(k, c, FILET_H, (0, 1), "metal_brosse") + filet_net(k, c, LEVRE_H, (0,), "metal_brosse")


def bord_filet(nom):
    """(carte, contour) des filets : corde a moins de .0045 in (6 degres par pan dans les coins), que la tole recouvre de .020"""
    k, c = F.contour(nom); return k, leger(k, courbe(c), .0045, 5.0, plan=.0045)


def bandes(p, m, garde, n):
    """anneau de m segments de profil dont on ne garde que les bandes visibles (n : nombre de troncons) : objet ouvert"""
    g = [i for i in range(m * n) if i % m in garde]; p.f, p.uv, p.m = ([L[i] for i in g] for L in (p.f, p.uv, p.m)); p.v, p.f = utiles(p.v, p.f); return p


def hublots(L):
    AV, AR = ("F1", "R1"), ("F2", "R3", "R4"); lieu = dict(F1="premier hublot gauche", F2="deuxième hublot gauche", F3="hublot de la porte de cabine", R1="premier hublot droit", R2="hublot de l'issue de secours", R3="troisième hublot droit", R4="quatrième hublot droit"); os_ = dict(F3="PORTE_CABINE", R2="ISSUE")
    for h in ("F1", "F2", "F3", "R1", "R2", "R3", "R4"):
        c = F.cote(h); L.append(dict(p=hublot(h, "VITRE_HUBLOT_" + h), nom="VITRE_HUBLOT_" + h, os_=os_.get(h, "FUSELAGE"), libelle="Vitres du " + lieu[h] + " : glace extérieure bombée et vitre intérieure teintée, à opacité réglable", ref="[M] [R]", eclate=(16 * c, 3, 0), atlas="V", ouvert=1))
    for noms, suf, g in ((AV, "AV", "FUSELAGE"), (AR, "AR", "FUSELAGE"), (("F3",), "F3", "PORTE_CABINE"), (("R2",), "R2", "ISSUE")):
        p = Piece()
        for h in noms: p = p + joint_hublot(h)
        L.append(dict(p=coque(p, "VITRE_HUBLOT_JOINT_" + suf), nom="VITRE_HUBLOT_JOINT_" + suf, os_=g, libelle="Deux filets de métal clair de hublot, de 3 et 2,5 mm : l'un au ras de la tôle, l'autre au bord de l'encadrement derrière la glace", ref="[M] N330KT, N961PG", eclate=(0, 9, 0) if len(noms) > 1 else (9 * F.cote(noms[0]), 2, 0), atlas="R", ouvert=1, part1=.6))
    for noms, suf, g, atl in ((AV + AR, "FUS", "FUSELAGE", "C"), (("F3",), "F3", "PORTE_CABINE", "D"), (("R2",), "R2", "ISSUE", "D")):
        q = []; piece = "VITRE_HUBLOT_CADRE_" + suf
        for h in noms: k, C, b, s = pave(h); q += cadre_hublot(h, D_GARNI if h == "R2" else -F.GARNI) + [facettes(plaque(k, C, D_PAVE, D_TEINTE + .03, .015, "ecran"), [0, 1] + [2 + 2 * i for i in range(len(C))])]; etiquette_pave(h, piece, k, b, s)
        L.append(dict(p=reunit(piece, q), nom=piece, os_=g, libelle="Encadrement de hublot : tranche grise vue du dehors, quatre gradins clairs derrière la vitre teintée, jonc poli, embrasure claire et lisse qui rejoint la garniture ; commande de teinte en relief", ref="[M] EB237652 et guide officiel, hauteur [M] F-HAHF, N330KT et N960DH, profondeurs [M] par parallaxe, largeur du congé [P]", eclate=(0, -8, 0) if len(noms) > 1 else (-8 * F.cote(noms[0]), 0, 0), atlas=atl, densite=.8, ouvert=1))


# ================================================================== lignes peintes
LIGNES = []                                       # les joints du cadre sont remplis de mastic clair sur les quatre photos : modelises avec la couture (joints_cadre), pas peints


# ================================================================== issue de secours (groupe ISSUE) : panneau bouchon qui s'ouvre vers l'interieur
#   Repere local des poignees : origine sur la peau (u -22,9 ; a -182,9), X vers l'avant, Y vers le toit, Z vers le dehors. Bord haut de l'ouverture a Y = +1,63.
KI, A_P = T.Carte(-75), -182.9                    # milieu des poignees, du cache et du hublot R2 [M] dehors -182,9 ; dedans -182,3 (F-HAHF) et -183,4 (guide)
HAUT_GARNI = -27.0; A_GARNI = (-171.3, -193.7)    # ligne haute et bords de la garniture mobile [M] EB237652, guide officiel
A_TABLE = (-172.47, -193.03)                      # troncon mobile de la tablette et du panneau de cuir, entre les bouts fixes de `cabine`
CACHE_U, CACHE_A = (-25.7, -19.1), 2.95           # cache de la poignee [M] guide officiel (u -25,7 a -18,9), EB237652 (largeur 5,7 a 6,2)
LOGE = [(-25.55, 2.68), (-25.55, -2.68), (-19.85, -2.68), (-19.85, 2.68)]      # logement de la poignee, derriere le cache (u, a - A_P)
AXE_Y, AXE_Z = 1.10, -1.95                        # axe de la poignee interieure
D_GARNI = -2.73                                   # face vue de la garniture mobile ; le conge du hublot R2 s'y raccorde
D_GRAIN = .7                                      # finesse des garnitures a grain fin de la planche T : la meme que dans pieces_fus_escalier.py (un seul carreau de grain par planche)


def issue_une_face(o, cache=("cuivre",)):
    """tole vue d'un seul cote : retire les faces de finition `cache` (dos jamais vu) et met le chanfrein du bord dans la carte de sa face ; formes et normales inchangees."""
    me = o.data; lis = lambda c, a, k: (lambda z: (c.foreach_get(a, z), z.reshape(-1, k) if k > 1 else z)[1])(np.zeros(len(c) * k, np.float32 if k > 1 else np.int32)).copy(); h = lambda q: q[:, [0, 2, 1]] * [1, 1, -1]; V = h(lis(me.vertices, "co", 3)) / IN; NN = h(lis(me.corner_normals, "vector", 3)); U = lis(me.uv_layers[0].data, "uv", 2).astype(float); F_ = [tuple(p.vertices) for p in me.polygons]; d = [p.loop_start for p in me.polygons]; M = [me.materials[p.material_index].name for p in me.polygons]
    G = [i for i in range(len(F_)) if M[i] not in cache]; E = {(F_[i][k], F_[i][(k + 1) % 3]): (i, k) for i in G if len(F_[i]) == 3 for k in range(3)}; S_ = {}; Q = []
    for i in G:
        f = F_[i]
        if len(f) != 4: continue
        for k in range(4):
            j = E.get((f[(k + 1) % 4], f[k]))
            if j is None or M[j[0]] != M[i]: continue
            a, b = d[j[0]] + (j[1] + 1) % 3, d[j[0]] + j[1]; c = U[d[j[0]] + (j[1] + 2) % 3]; A, B = V[f[k]], V[f[(k + 1) % 4]]; x = (B - A) / np.linalg.norm(B - A); u = (U[b] - U[a]) / np.linalg.norm(U[b] - U[a]); v = np.array([-u[1], u[0]]); v = -v if (c - U[a]) @ v > 0 else v; Q.append((i, k, U[a].copy(), U[b].copy()))
            for q in ((k + 2) % 4, (k + 3) % 4): w = V[f[q]] - A; s = w @ x; S_.setdefault(f[q], []).append(U[a] + s * u + np.linalg.norm(w - s * x) * v)
    for i, k, ua, ub in Q:
        U[d[i] + k], U[d[i] + (k + 1) % 4] = ua, ub
        for q in ((k + 2) % 4, (k + 3) % 4): U[d[i] + q] = np.mean(S_[F_[i][q]], 0)
    n = sorted({v for i in G for v in F_[i]}); r = {a: b for b, a in enumerate(n)}; c = [d[i] + k for i in G for k in range(len(F_[i]))]; nom = o.name; jette(o); o = T._objet(nom, V[n], [tuple(r[v] for v in F_[i]) for i in G], NN[c], U[c], [M[i] for i in G]); o["ouvert"] = 1; return o


def issue_recarte(p, seuil=52.0, haut=.30):
    """Rattache a la carte de chaque face plane les chanfreins, conges et petits rebords qui la touchent sous moins de `seuil` degres : la matiere passe l'arete sans couture et le fichier du jeu perd un quart de ses sommets. La forme ne change pas."""
    n = len(p.f)
    if n < 5: return p
    v = np.asarray(p.v, float); ids = np.unique(np.round(v * 1e4 + .137).astype(np.int64), axis=0, return_inverse=True)[1].ravel(); N = np.zeros((n, 3)); E = {}
    for i, f in enumerate(p.f):
        q = v[list(f)]; N[i] = np.cross(q[1:-1] - q[0], q[2:] - q[0]).sum(0) / 2
        for k in range(len(f)):
            a, b = int(ids[f[k]]), int(ids[f[(k + 1) % len(f)]])
            if a != b: E.setdefault((min(a, b), max(a, b)), []).append((i, k, a < b))
    A = np.linalg.norm(N, axis=1); U = N / np.maximum(A, 1e-12)[:, None]; vois = [[] for _ in range(n)]; pere = list(range(n))
    def racine(i):
        while pere[i] != i: pere[i] = pere[pere[i]]; i = pere[i]
        return i
    for q in E.values():
        if len(q) != 2: continue
        (i, k, s), (j, l, t) = q
        if i == j or s == t or p.m[i] != p.m[j]: continue
        vois[i].append(j); vois[j].append(i); a, b, c, d = p.uv[i][k], p.uv[i][(k + 1) % len(p.f[i])], p.uv[j][l], p.uv[j][(l + 1) % len(p.f[j])]
        if max(abs(a[0] - d[0]), abs(a[1] - d[1]), abs(b[0] - c[0]), abs(b[1] - c[1])) < 2e-4: pere[racine(i)] = racine(j)
    G = {}; bases = []
    for i in range(n): G.setdefault(racine(i), []).append(i)
    for g in G.values():      # ilots plans dont la carte est a l'echelle : les bases
        s, a = N[g].sum(0), A[g].sum()
        if a < 1e-5 or np.linalg.norm(s) < .9999 * a: continue
        z = s / np.linalg.norm(s); x = np.eye(3)[int(np.argmin(np.abs(z)))]; x = x - (x @ z) * z; x /= np.linalg.norm(x); y = np.cross(z, x); q = np.concatenate([v[list(p.f[i])] for i in g]); u = np.concatenate([np.asarray(p.uv[i], float) for i in g]); o = q[0]; B = np.c_[(q - o) @ x, (q - o) @ y, np.ones(len(q))]; X = np.linalg.lstsq(B, u, rcond=None)[0]
        if np.abs(B @ X - u).max() < 2e-3 and .6 < abs(np.linalg.det(X[:2])) < 1.6: bases.append((a, g, z, o, x, y, X))
    bases.sort(key=lambda b: -b[0]); pris = np.zeros(n, bool); aire_ = {i: b[0] for b in bases for i in b[1]}; c = math.cos(math.radians(seuil)); uv = list(p.uv)
    for a, g, z, o, x, y, X in bases:
        file = [i for i in g if not pris[i]]; pris[file] = True
        while file:
            for j in vois[file.pop()]:
                if pris[j] or aire_.get(j, 0) > .5 * a or U[j] @ z < c: continue
                q = v[list(p.f[j])] - o
                if np.abs(q @ z).max() > haut: continue
                pris[j] = True; uv[j] = [tuple(w) for w in np.c_[q @ x, q @ y, np.ones(len(q))] @ X]; file.append(j)
    p.uv = uv; issue_aligne(p)
    if not hasattr(p, "angle"): p.angle = 50.0
    return p


def issue_aligne(p):
    """tourne la carte de chaque ilot pour que ses plus longues aretes suivent la grille des pixels : en biais, un chanfrein plus etroit qu'un pixel est rendu en dents de corde."""
    n = len(p.f); v = np.asarray(p.v, float); ids = np.unique(np.round(v * 1e4 + .137).astype(np.int64), axis=0, return_inverse=True)[1].ravel(); E = {}; pere = list(range(n)); N = np.zeros((n, 3))
    def racine(i):
        while pere[i] != i: pere[i] = pere[pere[i]]; i = pere[i]
        return i
    for i, f in enumerate(p.f):
        q = v[list(f)]; w = np.cross(q[1:-1] - q[0], q[2:] - q[0]).sum(0); N[i] = w / max(np.linalg.norm(w), 1e-12)
        for k in range(len(f)):
            a, b = int(ids[f[k]]), int(ids[f[(k + 1) % len(f)]])
            if a != b: E.setdefault((min(a, b), max(a, b)), []).append((i, k, a < b))
    interne = set()
    for q in E.values():
        for x in range(len(q)):
            for y in range(x + 1, len(q)):
                (i, k, s), (j, l, t) = q[x], q[y]; a, b, c, d = p.uv[i][k], p.uv[i][(k + 1) % len(p.f[i])], p.uv[j][l], p.uv[j][(l + 1) % len(p.f[j])]
                if s == t: c, d = d, c
                if i != j and max(abs(a[0] - d[0]), abs(a[1] - d[1]), abs(b[0] - c[0]), abs(b[1] - c[1])) < 2e-4:
                    pere[racine(i)] = racine(j)
                    if N[i] @ N[j] > .985: interne |= {(i, k), (j, l)}      # arete lisse : elle ne marque rien
    G = {}
    for i in range(n): G.setdefault(racine(i), []).append(i)
    uv = list(p.uv)
    for g in G.values():
        U = [np.asarray(uv[i], float) for i in g]; S = np.array([[*u[k], *u[(k + 1) % len(u)]] for i, u in zip(g, U) for k in range(len(u)) if (i, k) not in interne]).reshape(-1, 4); d = S[:, 2:] - S[:, :2]; l = np.linalg.norm(d, axis=1); d, l = d[l > 1e-6], l[l > 1e-6]
        if not len(l): continue
        t = np.degrees(np.arctan2(d[:, 1], d[:, 0])) % 90.0; c = t[l > .3 * l.max()]; e = np.abs((t[None] - c[:, None] + 45.0) % 90.0 - 45.0); s = (l * l * np.clip(1 - e / 1.5, 0, 1)).sum(1); k = int(s.argmax())
        if s[k] < .2 * (l * l).sum(): continue
        w = c[k] if c[k] < 45 else c[k] - 90.0; m = np.abs((t - c[k] + 45.0) % 90.0 - 45.0) < 1.5; w += float((((t[m] - c[k] + 45.0) % 90.0 - 45.0) * l[m] ** 2).sum() / (l[m] ** 2).sum())
        if abs(w) < .1: continue
        a = math.radians(-w); R = np.array([[math.cos(a), math.sin(a)], [-math.sin(a), math.cos(a)]]); o = np.concatenate(U).mean(0)
        for i, u in zip(g, U): uv[i] = [tuple(x) for x in (u - o) @ R + o]
    p.uv = uv; return p


def issue_ouvre(p, cache=("cuivre",)):
    """coque ouverte : d'un solide ferme (sens des faces deja vers le dehors), retire les faces jamais vues, marquees "cuivre" """
    q = Piece(); q.v = p.v; k = [i for i in range(len(p.f)) if p.m[i] not in cache]; q.f, q.uv, q.m = [p.f[i] for i in k], [p.uv[i] for i in k], [p.m[i] for i in k]; V = np.asarray(p.v, float); c = V.mean(0); s = sum(float((V[f[0]] - c) @ np.cross(V[f[j]] - c, V[f[j + 1]] - c)) for f in p.f for j in range(1, len(f) - 1))
    if s < 0: q.f, q.uv = [tuple(f)[::-1] for f in q.f], [list(u)[::-1] for u in q.uv]
    n = sorted({i for f in q.f for i in f}); r = {a: b for b, a in enumerate(n)}; q.v = V[n]; q.f = [tuple(r[i] for i in f) for f in q.f]; q.sens = True; return q


def _ci(tol=.02, lmax=3.4):
    k, c = F.contour("issue"); return leger(k, c, tol, lmax)


def _vers_le_haut(C, W):
    """part de la normale du contour dirigee vers le toit (0 sur les cotes et en bas, 1 en haut) et vers le bas"""
    return np.clip(-W[:, 0], 0, 1), np.clip(W[:, 0], 0, 1)


def coupe_garniture_issue(k):
    """Coupe a demander a la garniture fixe de `cabine` autour de l'issue, dans la carte k : +0,8 in sur les cotes et en bas, +2,35 in en haut. Le panneau bascule par le haut en glissant vers le toit de .87 in par pouce rentre : avec +0,8 partout son bord haut traverse la garniture."""
    c = T.serre(F.contour("issue")[1], .6, 1.2); W = T._dehors(c); h, _ = _vers_le_haut(c, W); q = c + (F.BORD_GARNI + 1.60 * h)[:, None] * W; return k.de_theta(np.stack([T.tour(KI.theta(q[:, 0], q[:, 1])), q[:, 1]], 1))


def _u_y(y, a, d):
    """u du point de la paroi droite a la hauteur y, profondeur d"""
    g = np.linspace(-9, 7, 161); Y = KI.point(np.stack([g, np.full(161, a)], 1), d)[:, 1]; return float(np.interp(-y, -Y, g))


def _tablette():
    """hauteur du dessus des tablettes de `cabine`, pour rester dans leur prolongement"""
    try: return float(importlib.import_module("pieces_fus_cabine").YT)
    except Exception: return 10.4


def tole_dos_leger(nom, k, C, trous=(), d0=-.05, fin_dos="primaire_vert", plan=.06, **m):
    """T.tole dont le dos, cache dans le panneau, est une nappe a peu de points"""
    o = T.tole(nom, k, C, trous=trous, d0=d0, dos=False, **m); me = o.data; e = lambda q: np.array([x[:] for x in q])[:, [0, 2, 1]] * [1, 1, -1]; f = [me.materials[p.material_index].name for p in me.polygons]
    g = (e([v.co for v in me.vertices]) / IN, [tuple(p.vertices) for p in me.polygons], e([n.vector for n in me.corner_normals]), np.array([u.uv[:] for u in me.uv_layers[0].data]), f); jette(o); l = lambda c: leger(k, c, .06, 8.0, plan=plan); P, Tr, _, _ = T.triangule(l(C), [l(c) for c in trous], (9.0, 14.0)); N = k.normale(P); r = Tr[:, ::-1]
    o = reunit(nom, [g, (k.point(P) + d0 * N, r.tolist(), -N[r].reshape(-1, 3), (P[r] * [-1, 1]).reshape(-1, 2) + [2000, 0], [fin_dos] * len(r))]); o["ouvert"] = 1; return o      # ses bords ne sont pas soudes a ceux de la face


def issue_peau():
    c = leger(KI, F.contour("issue")[1], .02, 3.6, plan=.005); n = np.array([(-23.20, 1.62), (-23.20, -1.62), (-20.42, -1.62), (-20.42, 1.62)]) + [0, A_P]; v = leger(KI, T.arrondi(n, [.15, .15, .25, .25], .1), .005, 1.7)
    o = T.tole("ISSUE_PEAU", KI, T.decale(c, -J), trous=[T.serre(T.propre(T.direct(F.dans(KI, "R2", J))), 3.8, 5.0), T.decale(v, .006)], d0=-.05, d1=0.0, maille=(4.0, 9.0), biseau=.012, bord=(3.4, 4.0), fin="fuselage_ext", dos=False); o["ouvert"] = 1; return o, v      # son dos est enferme entre la tole et l'habillage


def issue_structure(v):
    """cadre du panneau : tole pliee a large face [O] fig. 7.3.14, et la cuvette noire du volet exterieur ; les quatre raidisseurs, entre la tole et la garniture, ne se voient jamais"""
    c = _ci(.022, 4.6); p = issue_ouvre(anneau(KI, c, [(-.14, -.07), (-.14, -.62), (.55, -.62), (.55, -.97), (-1.15, -.97)], ["joint_noir"] * 4 + ["cuivre"]))      # le chant se voit dans la fente, l'aile et son bord sous le panneau qui s'ouvre : garnis de noir
    bac = cuvette(KI, T.decale(leger(KI, v, .02, 3.4), .06), .07, -.06, -.40, "plastique_noir"); bac.m = ["cuivre" if i == 0 or i % 3 == 2 else m for i, m in enumerate(bac.m)]; r = p + issue_ouvre(bac); r.sens = True; r.angle = 100.0; return r      # le dehors de la cuvette est enferme dans le panneau


def cuvette(K, C, ep, haut, fond, fin):
    """bac ouvert vers le dehors : contour interieur C, parois et fond d'epaisseur ep"""
    C = T.direct(C); n = len(C); E = T.decale(C, ep); V = np.concatenate([K.point(E, haut), K.point(E, fond - ep), K.point(C, haut), K.point(C, fond)]); L = T.longueur(C); Q = [tuple(range(n, 2 * n))[::-1], tuple(range(3 * n, 4 * n))]; U = [[(-x, y) for x, y in E[::-1]], [(x + 40, y) for x, y in C]]
    for i in range(n):
        j = (i + 1) % n
        for z, (a, b) in enumerate(((n, 0), (0, 2 * n), (2 * n, 3 * n))): Q.append((a + i, a + j, b + j, b + i)); U.append([(200 + 50 * z + L[i], 0), (200 + 50 * z + L[i + 1], 0), (200 + 50 * z + L[i + 1], .4), (200 + 50 * z + L[i], .4)])
    return Piece().ajoute(V, Q, U, fin)


def issue_joint():
    p = issue_ouvre(anneau(KI, _ci(.014, 4.8), [(-.10, -.52), (-.085, -.26), (.0, -.165), (.15, -.150), (.25, -.225), (.27, -.55)], ["cuivre"] + ["joint_caoutchouc"] * 4 + ["cuivre"])); p.angle = 80.0; return p      # boudin rond ; son dos est colle a l'aile, son flanc interieur a l'ame


def issue_cadre():
    """encadrement fixe : levre d'appui derriere la peau, paroi evasee en haut (le panneau y glisse vers le toit), retour contre la garniture ; en bas, le retour descend jusqu'au mur de cuir"""
    c = _ci(.02, 4.2); W = T._dehors(c); h, b = _vers_le_haut(c, W); wl = .64 + .42 * b ** 4; wf = .76 + 1.56 * h + .38 * b ** 4; P = KI.point(c); yt = _tablette(); f = wf + .36; q = c + f[:, None] * W
    R = np.array([(_u_y(5.93, A_TABLE[0], -2.45), A_TABLE[0] + .62), (_u_y(5.93, A_TABLE[1], -2.45), A_TABLE[1] - .62)]); ce = c.mean(0); L = [np.array([(ce[0], R[0, 1]), (R[0, 0], R[0, 1]), (R[1, 0], R[1, 1]), (ce[0], R[1, 1])])]; z, ok = vers(ce, q, L); m = (P[:, 1] < yt + .4) & ok; q[m] = z[m]
    e = lambda x: c + (np.broadcast_to(x, len(c)))[:, None] * W; X_ = [(e(.12), -.07), (e(.12), -.13), (e(wl), -.13), (e(wf), -2.45), (q, -2.45), (e(wl + .10), -.07)]
    p = issue_ouvre(couronne(KI, np.stack([x for x, _ in X_], 1), np.broadcast_to([d for _, d in X_], (len(c), len(X_))), ["cadre_porte_gris"] * 4 + ["cuivre"] * 2)); p.angle = 42.0      # le dos, contre la structure, ne se voit jamais
    for a, s in ((A_TABLE[0] + .05, 1), (A_TABLE[1] - .05, -1)):       # joues noires derriere les bouts du cuir fixe : pas de vide a cote de l'ouverture
        x0 = float(KI.point([(0.0, a)], -2.40)[0, 0]); p = p + issue_ouvre(boite((x0, -21.78), (5.99, yt - .80), (a, a + s * .55) if s > 0 else (a + s * .55, a), "garniture_noire"), ())
    p.sens = True; return p


def issue_dos_bord(o, C, lo):
    """dos de la garniture, seulement la ou elle deborde du panneau : on le voit du dehors quand l'issue bascule ou est deposee ; ailleurs il touche le panneau. Il part du bord du chant et passe sous le cadre."""
    from mathutils import Vector; from mathutils.geometry import delaunay_2d_cdt
    C = T.serre(T.propre(T.direct(C)), 4.0, 5.0); q = T.serre(F.contour("issue")[1], .2, .2); cote = lambda u, s: (s * q[np.abs(q[:, 0] - u) < .15][:, 1] * 1.0).max() * s - .05 * s; ut = q[:, 0].min() + .05; A = {1: q[:, 1].max(), -1: q[:, 1].min()}; rive = []
    for s in (1, -1): coin = q[np.argmax(-q[:, 0] + s * q[:, 1])] + [.04, -.04 * s]; b = [(u, cote(u, s)) for u in np.linspace(-.3, -21.3, 4)] + [tuple(coin), (ut, A[s] - 3.0 * s)]; rive += b if s > 0 else b[::-1]
    c = T.direct(np.array(rive)); lo = T.decale(T.direct(lo), .03); E = []; k = .5; i0 = 0; L = (C, c, lo)
    for b in L: E += [(i0 + i, i0 + (i + 1) % len(b)) for i in range(len(b))]; i0 += len(b)
    r = delaunay_2d_cdt([Vector((float(x), float(y * k))) for x, y in np.concatenate(L)], E, [], 0, 1e-7, True); P = np.array([(z[0], z[1] / k) for z in r[0]]); t = np.array([tuple(z) for z in r[2]], int); vec = lambda t: (P[t[:, 1]] - P[t[:, 0]], P[t[:, 2]] - P[t[:, 0]]); aire = lambda t: (lambda e, f: e[:, 0] * f[:, 1] - e[:, 1] * f[:, 0])(*vec(t)); g = P[t].mean(1)
    t = t[T.dedans(g, C) & ~T.dedans(g, c) & ~T.dedans(g, lo) & (np.abs(aire(t)) > .004)]; h = np.where(T.distance(P, C) < .002, -2.6805, np.where(T.distance(P, lo) < .002, -2.655, -2.56)); X, N = KI.point(P, h), KI.normale(P); m = (np.cross(X[t[:, 1]] - X[t[:, 0]], X[t[:, 2]] - X[t[:, 0]]) * N[t[:, 0]]).sum(1) < 0; t[m] = t[m][:, ::-1]
    me = o.data; e = lambda w: np.array([x[:] for x in w])[:, [0, 2, 1]] * [1, 1, -1]; nom = o.name; G = (e([v.co for v in me.vertices]) / IN, [tuple(p.vertices) for p in me.polygons], e([n.vector for n in me.corner_normals]), np.array([u.uv[:] for u in me.uv_layers[0].data]), [me.materials[p.material_index].name for p in me.polygons]); jette(o)
    o = reunit(nom, [G, (X, t.tolist(), N[t].reshape(-1, 3), P[t].reshape(-1, 2) + [3000, 0], [CREME] * len(t))]); o["ouvert"] = 1; print("dos de bordure :", len(t), "triangles"); return o


def issue_garniture(yt):
    """habillage clair du panneau, de la tablette a la ligne haute ; decoupes du hublot et du logement ; bord replie jusqu'au cadre"""
    a0, a1 = A_GARNI; t0, t1 = A_TABLE; ub = lambda y, a: _u_y(y, a, -2.67); B = [(HAUT_GARNI, a0), (HAUT_GARNI, a1), (ub(yt + .13, a1), a1), (ub(yt + .13, t1), t1), (ub(yt + .025, t1 + .03), t1 + .03), (ub(yt + .025, t0 - .03), t0 - .03), (ub(yt + .13, t0), t0), (ub(yt + .13, a0), a0)]; C = T.arrondi(B, [.35, .35, .12, .02, .02, .02, .02, .12], .15)
    lo = T.arrondi(np.array(LOGE) + [0, A_P], [.35, .35, .8, .8], .3); o = T.tole("ISSUE_GARNITURE", KI, leger(KI, C, .012, 4.4), trous=[trou_garniture(KI, "R2", .04), leger(KI, lo, .02, 3.0)], d0=D_GARNI, d1=-2.64, maille=(3.6, 9.0), biseau=.05, fin="cuivre", fin_dos=CREME, fin_chant=CREME, bord=(4.0, 5.0)); o = issue_dos_bord(issue_une_face(o), leger(KI, C, .012, 4.4), leger(KI, lo, .06, 6.0))
    c = _ci(.027, 5.0); m = (c[:, 0] < -23.0) & (np.abs(c[:, 1] - A_P) < 2.9); i = int(np.nonzero(m)[0][0]) if m.any() else 0; c = np.roll(c, -i, 0); m = np.roll(m, -i); k = c[~m]
    if not m.any(): j = int(np.argmin(np.linalg.norm(c - [c[:, 0].min(), A_P], axis=1))); k = np.roll(c, -j - 1, 0)
    s = 1 if k[0, 1] > k[-1, 1] else -1; ut = lambda a: float(np.interp(a, [-190, -176], [-24.46, -24.57])); k = np.r_[[(ut(A_P + s * 2.74), A_P + s * 2.74)], k, [(ut(A_P - s * 2.74), A_P - s * 2.74)]]; r = issue_ouvre(anneau(KI, k, [(.10, -.99), (.09, -1.60), (.04, -2.65), (-.02, -2.65), (.04, -.99)], [CREME] * 3 + ["cuivre", CREME], ferme=False)); return [o, r]


def issue_rebord(yt):
    """troncon mobile de la tablette et panneau de cuir noir au-dessous, dans le prolongement de ceux de `cabine`"""
    a = np.linspace(A_TABLE[0], A_TABLE[1], 6); X0 = [float(KI.point([(_u_y(yt, q, -2.67), q)], -2.67)[0, 0]) for q in a]; x = -np.interp(a, [-193.15, -172.35], [19.3, 21.3]); G = np.array([[(w, yt + .045, q), (w + .10, yt, q), (x_ - .30, yt, q), (x_ - .10, yt - .04, q), (x_, yt - .16, q), (x_, yt - .56, q), (x_ - .08, yt - .70, q), (x_ - .30, yt - .75, q), (w, yt - .75, q)] for q, w, x_ in zip(a, X0, x)]); p = _nappe(G, "bois_vernis")
    mur = lambda q: float(np.interp(q, [-193.5, -189.5, -150], [20.75, 21.0, 21.6])); r = [0, .10, .45]; f = lambda s: float(np.interp(s, [0, .10, .45], [-.30, -.09, 0])); l = A_TABLE[0] - A_TABLE[1]; s = np.r_[r, l * .28, l * .5, l * .72, l - .45, l - .10, l]; y0, y1 = 6.33, yt - .73; h = y1 - y0; t = np.r_[r, h * .5, h - .45, h - .10, h]
    V = np.array([[(-(mur(A_TABLE[0] - q) - max(f(min(q, l - q)) + f(min(y, h - y)) + .12 * math.sin(math.pi * q / l) * math.sin(math.pi * y / h), -.36)), y0 + y, A_TABLE[0] - q) for q in s] for y in t]); a = np.linspace(A_TABLE[0] - .05, A_TABLE[1] + .05, 5); B = np.array([[(-mur(q) - .30, y0 + .04, q) for q in a], [(float(KI.point([(_u_y(y0 + .04, q, -3.45), q)], -3.45)[0, 0]), y0 + .04, q) for q in a]])
    e = np.array([0, .08, 0]); m = len(a); W = np.concatenate([B.reshape(-1, 3), B.reshape(-1, 3) + e]); Q = [(i, i + 1, m + i + 1, m + i) for i in range(m - 1)]; Q += [tuple(2 * m + i for i in f)[::-1] for f in Q]; b = list(range(m)) + list(range(2 * m - 1, m - 1, -1)); Q += [(b[i], 2 * m + b[i], 2 * m + b[(i + 1) % len(b)], b[(i + 1) % len(b)]) for i in range(len(b))]
    p = p + Piece().ajoute(W, Q, [[(float(W[i, 2]) + 700, float(W[i, 0] + W[i, 1])) for i in f] for f in Q], NOIR)          # fond noir sous le cuir : assis bas ou debout dans l'allee, on voyait l'appret vert du panneau par la fente au-dessus du mur de cuir fixe
    return p, _dalle(V, (-.45, 0, 0), "cuir_noir", NOIR)


def _nappe(G, fin):
    """solide : sections fermees G (m, n, 3) tendues l'une a l'autre, bouts plats"""
    m, n, _ = G.shape; u = np.r_[0, np.cumsum(np.linalg.norm(np.roll(G[0], -1, 0) - G[0], axis=1))]; v = np.r_[0, np.cumsum(np.linalg.norm(np.diff(G[:, 1], axis=0), axis=1))]; Q, U = [], []; c = G[0].mean(0); q0 = np.cross(G[0, 1] - G[0, 0], G[1, 0] - G[0, 0]) @ (G[0, 0] - c); sg = q0 > 0
    for i in range(m - 1):
        for j in range(n):
            k = (j + 1) % n; f = (i * n + j, i * n + k, (i + 1) * n + k, (i + 1) * n + j); w = [(v[i], u[j]), (v[i], u[j + 1]), (v[i + 1], u[j + 1]), (v[i + 1], u[j])]; f, w = (f, w) if sg else (f[::-1], w[::-1]); Q.append(f); U.append(w)
    for i, s in ((0, not sg), (m - 1, sg)):
        f = [i * n + j for j in range(n)]; w = [(300 + 30 * i + float(G[i, j, 0]), float(G[i, j, 1])) for j in range(n)]; f, w = (f, w) if s else (f[::-1], w[::-1]); Q.append(tuple(f)); U.append(w)
    return Piece().ajoute(G.reshape(-1, 3), Q, U, fin)


def _dalle(G, dos, fin, fin_dos):
    """solide : face vue sur une grille G (m, n, 3), dos plat decale du vecteur dos, chants"""
    m, n, _ = G.shape; dos = np.asarray(dos, float); b = [(0, j) for j in range(n)] + [(i, n - 1) for i in range(1, m)] + [(m - 1, j) for j in range(n - 2, -1, -1)] + [(i, 0) for i in range(m - 2, 0, -1)]; B = np.array([G[i, j] for i, j in b]); x = np.median(G[..., 0]); Z = B.copy(); Z[:, 0] = x + dos[0]; V = np.concatenate([G.reshape(-1, 3), Z]); o = m * n; Q, U, M = [], [], []; g = np.cross(G[0, 1] - G[0, 0], G[1, 0] - G[0, 0]) @ dos < 0
    def pose(f, u, z): Q.append(tuple(f) if g else tuple(f)[::-1]); U.append(u if g else u[::-1]); M.append(z)
    for i in range(m - 1):
        for j in range(n - 1): f = [i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j]; pose(f, [(float(V[q, 2]), float(V[q, 1])) for q in f], fin)
    k = len(b); L = np.r_[0, np.cumsum(np.linalg.norm(np.roll(B, -1, 0) - B, axis=1))]
    for i in range(k): j = (i + 1) % k; pose([b[i][0] * n + b[i][1], o + i, o + j, b[j][0] * n + b[j][1]], [(400 + L[i], 0), (400 + L[i], .5), (400 + L[i + 1], .5), (400 + L[i + 1], 0)], fin)
    pose([o + i for i in range(k)][::-1], [(600 - float(Z[i, 2]), float(Z[i, 1])) for i in range(k)][::-1], fin_dos); return Piece().ajoute(V, Q, U, M)


def _local():
    return T.reperes(KI, [(-22.9, A_P)], 0.0)[0]


def _rond(x, y, r, n): t = 2 * math.pi * np.arange(n) / n; return [(x + r * math.cos(q), y + r * math.sin(q)) for q in t]


def issue_cache():
    """cache clair de la poignee : coins bas tres arrondis, trou de doigt et trou de goupille [M] [O]"""
    c = T.arrondi(np.array([(CACHE_U[0], CACHE_A), (CACHE_U[0], -CACHE_A), (CACHE_U[1], -CACHE_A), (CACHE_U[1], CACHE_A)]) + [0, A_P], [.45, .45, 1.0, 1.0], .25); r = lambda u, d, n: np.array(_rond(0, 0, d / 2, n)) + [u, A_P]
    return T.tole("ISSUE_CACHE", KI, leger(KI, c, .015, 3.4), trous=[r(-23.25, .78, 20), r(-21.5, .50, 16)], d0=-2.87, d1=-2.75, maille=(3.4, 6.0), biseau=.05, fin=CREME, fin_dos=CREME, bord=(3.4, 3.4))


def issue_poignee_int():
    """poignee interieure : plaque a decoupe pendue a son axe, deux bras a griffe qui traversent les fentes du cadre [O] fig. 7.3.14, plaquette n° 24"""
    M = _local(); d = AXE_Y; pl = X.adouci([(-1.50, d - .10), (1.50, d - .10), (1.66, -1.62), (-1.66, -1.62)], [.05, .05, .55, .55], 24); tr = X.adouci([(-.86, .42), (.86, .42), (1.05, -.60), (.50, -.60), (.28, -.40), (0, -.34), (-.28, -.40), (-.50, -.60), (-1.05, -.60)], [.14, .14, .10, .10, .12, .3, .12, .10, .10], 60)
    p = X.bloc(pl, AXE_Z - .06, AXE_Z + .06, .025, "rouge_peint", .025, [tr, _rond(0, -.98, .17, 16)]); b = tige(-1.52, 1.52, .17, 12, "acier_nu", .02); p = p + b.T(X.repere((0, d, AXE_Z), (1, 0, 0), (0, 1, 0)))
    g = X.adouci([(-.24, -.17), (.20, -.24), (.27, .30), (.33, .74), (.14, .93), (.03, .70), (-.05, .40), (-.24, .20)], .06, 45)      # bras : (Y, Z) autour de l'axe ; le bec passe la fente du logement et s'arrete contre le cadre
    for x in (-1.62, 1.62): p = p + extrusion(T.direct(g), -.08, .08, fin="acier_nu").T(X.repere((x, d, AXE_Z), (1, 0, 0), (0, 1, 0)))
    return p.T(M)


def _pose(p):
    """retire la face du dessous (Z minimal), plaquee sur une autre piece"""
    v = np.asarray(p.v, float); b = v[:, 2].min() + 1e-6; k = [i for i, f in enumerate(p.f) if not all(v[j, 2] <= b for j in f)]; p.f = [p.f[i] for i in k]; p.uv = [p.uv[i] for i in k]; p.m = [p.m[i] for i in k]; return p


def issue_ferrures():
    """logement de la poignee : fond gris a deux fentes, parois, deux ferrures a axe [O], et en bas les deux pieds qui portent sur le cadre"""
    M = _local(); x, y0, y1 = 2.72, -3.02, 2.02; f = [[(s * 1.62 - .26, -.12), (s * 1.62 + .26, -.12), (s * 1.62 + .26, 1.44), (s * 1.62 - .26, 1.44)] for s in (-1, 1)]; p = extrusion([(-x, y0), (x, y0), (x, y1), (-x, y1)], -1.25, -1.20, trous=f, fin="cadre_porte_gris")
    for s in (-1, 1):
        q = s * 1.88; p = p + extrusion(T.direct(X.adouci([(AXE_Y - .24, AXE_Z - .10), (AXE_Y + .06, AXE_Z - .24), (AXE_Y + .27, AXE_Z), (AXE_Y + .62, -1.21), (AXE_Y - .52, -1.21), (AXE_Y - .24, AXE_Z + .15)], [.1, .1, .1, 0, 0, .05], 45)), -.06, .06, fin="alu_brut").T(X.repere((q, 0, 0), (1, 0, 0), (0, 1, 0)))
        p = p + _pose(X.bloc(X.rect(.52, 1.10, .08, q + s * .24, -(AXE_Y + .05), 90), 1.20, 1.31, .02, "alu_brut")).T(np.diag([1.0, -1, -1, 1])) + _pose(extrusion(_rond(0, 0, .175, 6), -.03, .12, fin="cadmium_jaune")).T(X.repere((q + s * .06, AXE_Y, AXE_Z), (s, 0, 0), (0, 1, 0)))
        p = p + somme([_pose(extrusion(_rond(0, 0, .12, 6), -.03, .045, fin="visserie")).T(X.repere((q + s * .28, AXE_Y + .05 + t, -1.31), (0, 0, -1), (1, 0, 0))) for t in (-.32, .32)])
    p = p.T(M); lo = leger(KI, T.arrondi(np.array(LOGE) + [0, A_P], [.35, .35, .8, .8], .3), .02, 3.0); W = T._dehors(lo); h = np.clip(-W[:, 0], 0, 1); fo = lo - (.52 * h)[:, None] * W; R = np.stack([lo, fo, fo + .05 * W, lo + .05 * W], 1); p = p + couronne(KI, R, np.array([-2.655, -1.0, -1.0, -2.655]), "cadre_porte_gris")
    c = T.serre(F.contour("issue")[1], .3, .3)
    for a in (-178.1, -186.7): u = float(c[np.abs(c[:, 1] - a) < .6][:, 0].max()) + .50; p = p + plaque(KI, X.rect(1.42, .90, .14, u - .29, a, 90), -1.10, -.95, .03, "alu_brut")
    return p


def issue_poignee_ext(v):
    """volet affleurant de la poignee exterieure, avec son encoche de doigt en bas [M] F-HAHF, N961PG"""
    c = T.decale(v, -.006); t = np.linspace(-1.62, 1.62, 11); e = np.stack([-20.42 - .006 - .60 * np.cos(t) + .02, A_P + .04 + .33 * np.sin(t)], 1); u1 = c[:, 0].max(); e[0, 0] = e[-1, 0] = u1; q = np.array([p for p in c if not (p[0] > u1 - .02 and abs(p[1] - A_P - .04) < .37)]); d = T.direct(q)
    n = len(d); best = max(range(n), key=lambda j: np.linalg.norm(d[(j + 1) % n] - d[j]) * (min(d[j, 0], d[(j + 1) % n, 0]) > u1 - .3)); e = e if (d[(best + 1) % n, 1] - d[best, 1]) * (e[-1, 1] - e[0, 1]) > 0 else e[::-1]; C = np.r_[d[:best + 1], e, d[best + 1:]]
    return tole_dos_leger("ISSUE_POIGNEE_EXT", KI, T.propre(C), d0=-.055, d1=0.0, plan=.012, maille=(2.2, 3.4), biseau=.012, fin="fuselage_ext", bord=(3.0, 3.2))


def issue(L):
    yt = _tablette(); peau_, v = issue_peau(); aj = lambda p, nom, os_, lib, ref, ecl, atl="T", **k: L.append(dict(p=p, nom=nom, os_=os_, libelle=lib, ref=ref, eclate=ecl, atlas=atl, **k))      # planche T : tout le dedans ; D : la tole peinte par la livree et le volet
    aj(peau_, "ISSUE_PEAU", "ISSUE", "Panneau de l'issue de secours : tôle affleurante, sans vis, découpée pour le hublot et la poignée", "[M] N961PG, F-HAHF", (-15, 4, 0), "D")
    aj(issue_recarte(issue_structure(v)), "ISSUE_STRUCTURE", "ISSUE", "Cadre du panneau, garni de noir, et cuvette de la poignée extérieure", "[O] manuel, fig. 7.3.14 et 7.3.15", (-10, 3, 0), densite=.6, ouvert=1)
    aj(issue_joint(), "ISSUE_JOINT", "ISSUE", "Joint d'étanchéité du panneau : écrasé contre la lèvre du cadre fixe", "[O] fig. 7.3.14, section [E]", (-13, 3.5, 0), densite=.7, ouvert=1)
    aj(issue_cadre(), "ISSUE_CADRE", "FUSELAGE", "Cadre fixe de l'issue : lèvre d'appui et paroi évasée vers le toit, où glisse le panneau", "[E] déduit du mouvement", (-5, 1.5, 0), densite=.7)
    g, r = issue_garniture(yt); aj(g, "ISSUE_GARNITURE", "ISSUE", "Habillage intérieur du panneau, de la tablette à la ligne du plafond", "[M] F-HAHF, guide officiel", (9, 0, 0), densite=D_GRAIN, detail="GARNITURE"); aj(r, "ISSUE_GARNITURE_BORD", "ISSUE", "Bord replié de l'habillage, contre le cadre du panneau", "[E]", (5, 0, 0), densite=D_GRAIN, detail="GARNITURE", ouvert=1)
    r, cu = issue_rebord(yt); aj(issue_recarte(r), "ISSUE_REBORD", "ISSUE", "Tronçon de tablette qui part avec l'issue, et son fond noir", "[M] joints relevés sur F-HAHF", (13, -3, 0), densite=.7); aj(issue_recarte(cu), "ISSUE_REBORD_CUIR", "ISSUE", "Panneau de cuir noir sous la tablette, qui part avec l'issue", "[M] joints relevés sur F-HAHF", (13, -5, 0), densite=.7, detail="CUIR")
    aj(issue_cache(), "ISSUE_CACHE", "ISSUE_CACHE", "Cache de la poignée intérieure, à retirer d'abord (PULL COVER)", "[M] [O] plaquette n° 24", (15, 2, 0), densite=D_GRAIN, detail="GARNITURE"); aj(issue_recarte(issue_poignee_int()), "ISSUE_POIGNEE_INT", "ISSUE_POIGNEE_INT", "Poignée intérieure rouge : la tirer fait rentrer les deux griffes", "[O] fig. 7.3.14, plaquette n° 24 : forme et bande rouge ; [E] plaque entière rouge", (12, 2, 0))
    aj(issue_recarte(issue_ferrures()), "ISSUE_FERRURES", "ISSUE", "Logement et ferrures de la poignée, pieds du panneau", "[O] fig. 7.3.14, cotes [E]", (7, 1, 0), densite=.7, ouvert=1); aj(issue_poignee_ext(v), "ISSUE_POIGNEE_EXT", "ISSUE_POIGNEE_EXT", "Poignée extérieure affleurante : un doigt dans l'encoche la soulève", "[M] F-HAHF, N961PG", (-18, 6, 0), "D")
    n = lambda u, a: tuple(-KI.normale([(u, a)])[0]); o = lambda u, a, d: tuple(KI.point([(u, a)], d)[0]); M = _local(); R = (0, 0, -1)
    DECORS.append(dict(nom="issue_tirer_cache", sur="ISSUE_CACHE", o=o(-24.86, A_P, -2.87), n=n(-24.86, A_P), x=R, l=3.86, h=1.34, libelle="PULL COVER, TIRER LE CACHE : plaquette n° 24", ref="[O] [M]"))
    q = M @ [0, .72, AXE_Z - .06, 1]; DECORS.append(dict(nom="issue_tirer_poignee", sur="ISSUE_POIGNEE_INT", o=tuple(q[:3]), n=tuple(-M[:3, 2]), x=R, l=2.5, h=.36, plat="mediane", libelle="PULL TO OPEN : plaquette n° 24", ref="[O]"))
    DECORS.append(dict(nom="issue_sortie", sur="CABINE_GARNI_HAUT_D", o=o(-28.70, A_P + .75, -2.6), n=n(-28.70, A_P + .75), x=R, l=4.73, h=2.65, libelle="EXIT, SORTIE : plaquette n° 25", ref="[O] [M]"))
    DECORS.append(dict(nom="issue_bande_rouge", sur="ISSUE_POIGNEE_EXT", o=o(-22.14, A_P, 0), n=tuple(KI.normale([(-22.14, A_P)])[0]), x=(0, 0, 1), l=3.0, h=1.96, libelle="Repère rouge et consigne de la poignée extérieure", ref="[M], texte [E]"))


# ================================================================== module
def pieces():
    L = []; DECORS.clear(); _TOLES.clear(); pare_brise(L); laterales(L); hublots(L); issue(L)
    return L
