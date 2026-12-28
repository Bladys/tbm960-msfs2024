# -*- coding: utf-8 -*-
"""peau.py : LA peau interieure du TBM 960 (une seule surface lisse), les courbes communes qui la coupent, et les outils pour en tirer des panneaux.
numpy seulement ; marche avec $PY et dans Blender (bl). Donnees : peau_table.npz, a cote (ecrite par peau_construit.py ; ne pas la refaire sans prevenir les autres).

    import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src"); import peau as K

REPERES ET UNITES
  H       : pouces, x a gauche, y en haut, a vers le nez. Points 3D (n, 3).
  carte   : (s, a), pouces, tableaux (n, 2). s = longueur d'arc sur la peau EXTERIEURE depuis l'axe du toit, positive a GAUCHE ; a = axe vers le nez. Un point de la carte designe un point de S et le point de la peau exterieure en face.
  e       : hauteur en MILLIMETRES le long de la normale de S, positive vers la CABINE (e = -3 : 3 mm derriere la garniture).
  _mm     : tout ce qui finit ainsi est en mm, mesure SUR S (pas dans la carte).
  Normales vers la cabine ; faces dans le sens direct vues de la cabine.
  Vers le jeu : Maille.modele() (metres, x y z) ; Maille.blender() (metres, x, -z, y) ; vers_blender(m, nom) cree l'objet.

1. SURFACE
  K.point(q, e=0)            points H                     K.point([[30., -130.]], e=2.)
  K.normale(q)               normales vers la cabine      K.normale(q)
  K.exterieur(q, d=0)        peau exterieure, d en mm vers la cabine     K.exterieur(q, 1.2)      # dos de la tole
  K.epaisseur(q)             mm entre S et la peau exterieure
  K.flanc(y, a, cote)        carte du point de S a la hauteur y ; cote +1 gauche, -1 droite     K.flanc(5.37, -118.53, +1)
  K.dessus(x, a)             carte du point de S sous le toit, a l'abscisse x     K.dessus([6.9, -6.9], [-138.7, -138.7])
  K.vers_carte(P)            (q, e) : pied et hauteur en mm de points H quelconques     q, e = K.vers_carte(P_buse)      # e = saillie devant S
  K.courbures(q)             (k1, k2) en 1/m               K.zebre(P, N, oeil)   rayures de reflet 0..1

2. COURBES COMMUNES : K.C(nom) -> Courbe ; K.NOMS les liste, K.QUOI[nom] dit ce que c'est. La courbe est l'AXE du joint : chaque voisin recule de la moitie du jeu.
  "porte_pilote" "vitre_porte" "vitre_droite" "pare_brise_g" "pare_brise_d" "F1" "F2" "F3" "R1".."R4" "porte_cabine" "issue" "masque_g" "masque_d" "boite_masque_g" "boite_masque_d" "panneau_superieur"   (fermees)
  "montant_arriere_g/_d" "plafond_g/_d" "ceinture_g/_d" "bas_paroi_g/_d" "casquette_g/_d" "arche"   (ouvertes)
  K.verre(nom)               contour EXTERIEUR de l'ouverture (bord de la glace ou de la tole, dans la carte)     K.verre("F1")
  K.trou_plafond(nom)        contour d'un accessoire de plafond (ouvertures.json de la zone plafond)     K.trou_plafond("SUP_026")
  Courbe : .q points de carte (serres), .ferme, .longueur_mm ; .stations(pas_mm) abscisses mm, serrees dans les arrondis ; .a(l) carte ; .normale(l) carte, unitaire sur S, vers le DEHORS ; .p(l, e) points H
     c = K.C("porte_pilote"); l = c.stations(12); P = c.p(l)
  .decale(d_mm)              courbe parallele sur S, d > 0 vers le dehors     K.C("vitre_porte").decale(8)
  .proche(q)                 abscisse mm du point le plus proche et distance mm signee (+ dehors)     l, d = c.proche(K.flanc(20, -146, 1))
  .portion(l0, l1)           morceau ouvert de l0 a l1 (dans le sens de la courbe)
  K.bord(nom, "dedans" | "dehors", jeu_mm=4)   bord d'une piece : la courbe reculee de jeu/2 du bon cote     garniture = K.bord("porte_pilote", "dedans"); entourage = K.bord("porte_pilote", "dehors")
  K.contour([cotes], dedans, jeu_mm, coins_mm)  contour ferme compose de plusieurs courbes, chacune reculee de jeu/2, coins arrondis. Cote = nom, Courbe, ou (nom, (s, a)) : passer par la.
     devant = K.contour(["montant_arriere_g", "ceinture_g", "porte_cabine", "bas_paroi_g"], dedans=(55, -175), jeu_mm=1.5, coins_mm=5)
  K.decoupe(nom, jeu_mm=1.5)      LA DECOUPE COMMUNE : (boucle, [trous]) du panneau `nom`, prets pour panneau(). K.DECOUPES liste les quinze panneaux ; ils couvrent S sans vide ni recouvrement, jeux de porte compris. S'en servir plutot que de recomposer ses contours.
     ext, trous = K.decoupe("cabine_haut_g"); m = K.panneau(ext, trous, bord_mm=1.2, garde_mm=.8)
  K.ligne(pts)               courbe ouverte lisse par des points de carte     K.ligne([(40, -150), (41, -200)])

3. MAILLES : tout rend une Maille(V, N, F, UV, T) : points H, normales exactes, faces (n, 4) (-1 en 4e = triangle), UV en MILLIMETRES (diviser par la taille du motif), T = etiquette de chaque face.
  K.panneau(ext, trous=(), ...)   panneau decoupe : bord roule, rangs qui suivent les bords, grille de quadrilateres au milieu
     m = K.panneau(K.bord("porte_pilote", "dedans"), [K.C("vitre_porte")], bord_mm=2.5, retombee_mm=8, maille_mm=(22, 40))
     relief=f(q) -> mm ajoute une forme au-dessus de S (bourrelet, creux) ; les normales suivent. Etiquettes : "face" "bord" "chant".
     Poids : maille_mm (suivant s, suivant a), pas_mm (points des bords), n_arc (pas du bord roule). Chiffres mesures dans JOURNAL_peau.md ; pour les parois de cabine : maille_mm=(50, 100), pas_mm=30, n_arc=2.
  K.anneau(ext, trou, rangs)      le meme entre deux boucles, tout en quadrilateres     K.anneau(K.bord("F1", "dehors", 0).decale(40), K.C("F1"), rangs=4)
  K.gorge(courbe, jeu_mm=4, prof_mm=3)   joint noir continu au fond du jeu ; il passe sous les deux bords     K.gorge("porte_pilote")
  K.balayage(courbe, profil)      profil [(t, e)...] en mm (t vers le dehors, e vers la cabine) tire le long d'une courbe     K.balayage("ceinture_g", [(-5, 0), (-4, 1.5), (4, 1.5), (5, 0)])
  K.ebrasement(nom, d_verre_mm)   de la courbe de S au bord de la glace, en une nappe tangente a S     K.ebrasement("F1", 12)
  K.uv(q, q0)                     developpement en mm autour de q0 ; K.densite(m) -> (min, max) mm d'UV par mm reel ; K.detend(m) la rend constante
  m1 + m2, m.miroir(), m.etiquette("joint_noir"), m.triangles(), m.nb

4. CONTROLES
  K.controle_joint(A, B, courbe)  tous les 10 mm : jeu mm et decalage mm entre les deux pieces     r = K.controle_joint(porte, entourage, "porte_pilote"); r["jeu"].min(), abs(r["marche"]).max()
  K.ouvre(P, t, "PORTE_PILOTE")   points H de l'ouvrant, porte ouverte a t (0 a 1)
  K.degagement(V, "PORTE_PILOTE") plus petit passage en mm des points V de l'ouvrant dans la baie, sur toute la course (paroi de baie droite de la courbe commune au trou de la tole)

EXEMPLE COMPLET : voir exemple() en bas ; `$PY peau.py` le lance et ecrit les mesures.
Ce qui n'est PAS dans S : accoudoir, poche, jonc carbone, coffret superieur, joues de casquette : des volumes poses dessus (relief= ou pieces a part)."""
import os, json, math
import numpy as np
ICI = os.path.dirname(os.path.abspath(__file__)).replace("\\", "/"); T_ = ICI.split("refonte/porte6")[0]; IN = 25.4


# ================================================================== surface
_T = np.load(ICI + "/peau_table.npz"); _S0, _A0, _H = float(_T["s0"]), float(_T["a0"]), float(_T["h"]); _CS, _CX = _T["S"], _T["X"]
S_LIM, A_LIM = (-79.0, 79.0), (-282.5, -87.5)


def _poids(t, d):
    if d == 0: return [(1 - t) ** 3 / 6, (3 * t ** 3 - 6 * t * t + 4) / 6, (-3 * t ** 3 + 3 * t * t + 3 * t + 1) / 6, t ** 3 / 6]
    if d == 1: return [-(1 - t) ** 2 / 2, (9 * t * t - 12 * t) / 6, (-9 * t * t + 6 * t + 3) / 6, t * t / 2]
    return [1 - t, 3 * t - 2, 1 - 3 * t, t]


def _ev(C, q, ds=0, da=0):
    """spline bicubique et ses derivees (par pouce)"""
    q = np.asarray(q, float); u, v = (np.clip(q[..., 0], *S_LIM) - _S0) / _H, (np.clip(q[..., 1], *A_LIM) - _A0) / _H; i, j = np.floor(u).astype(int), np.floor(v).astype(int); wu, wv = _poids(u - i, ds), _poids(v - j, da); r = 0
    for k in range(4):
        r = r + wu[k][..., None] * sum(wv[l][..., None] * C[i + k - 1, j + l - 1] for l in range(4))
    return r / _H ** (ds + da)


def _q(q): return np.atleast_2d(np.asarray(q, float))
def _unit(v): return v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-15)


def normale(q, C=None):
    C = _CS if C is None else C; q = _q(q); return _unit(np.cross(_ev(C, q, 1, 0), _ev(C, q, 0, 1)))


def point(q, e=0.0):
    q = _q(q); P = _ev(_CS, q); return P if np.ndim(e) == 0 and e == 0 else P + normale(q) * (np.broadcast_to(np.asarray(e, float), q.shape[:1])[:, None] / IN)


def exterieur(q, d=0.0):
    q = _q(q); P = _ev(_CX, q); return P if np.ndim(d) == 0 and d == 0 else P + normale(q, _CX) * (np.broadcast_to(np.asarray(d, float), q.shape[:1])[:, None] / IN)


def metrique(q): Ss, Sa = _ev(_CS, _q(q), 1, 0), _ev(_CS, _q(q), 0, 1); return (Ss * Ss).sum(-1), (Ss * Sa).sum(-1), (Sa * Sa).sum(-1)


def courbures(q, C=None):
    """courbures principales, 1/m, |k1| >= |k2| ; positives quand la surface est creuse vue de la cabine"""
    C = _CS if C is None else C; q = _q(q); s, a, ss, sa, aa = (_ev(C, q, *k) for k in ((1, 0), (0, 1), (2, 0), (1, 1), (0, 2))); n = _unit(np.cross(s, a)); d = lambda x, y: (x * y).sum(-1); E, F, G, L, M, N = d(s, s), d(s, a), d(a, a), d(ss, n), d(sa, n), d(aa, n)
    W = E * G - F * F; K, H_ = (L * N - M * M) / W, (E * N - 2 * F * M + G * L) / (2 * W); r = np.sqrt(np.maximum(H_ * H_ - K, 0)); k1, k2 = H_ + r, H_ - r; g = np.abs(k1) >= np.abs(k2); return np.where(g, k1, k2) / .0254, np.where(g, k2, k1) / .0254


def _pas_carte(q, C=None):
    """grille grossiere pour demarrer les recherches"""
    s, a = np.arange(-74, 74.1, 2.), np.arange(-280, -89.9, 2.); Q = np.stack(np.meshgrid(s, a, indexing="ij"), -1).reshape(-1, 2); return Q, _ev(_CS if C is None else C, Q)


_G0 = None


def vers_carte(P, surface="S"):
    """points H -> (q, e) : pied de la normale et hauteur en mm (surface "X" : par rapport a la peau exterieure)"""
    global _G0
    P = np.atleast_2d(np.asarray(P, float)); C = _CS if surface == "S" else _CX
    if _G0 is None: _G0 = _pas_carte(None)
    q = np.concatenate([_G0[0][((p[:, None] - _G0[1][None]) ** 2).sum(-1).argmin(1)] for p in np.array_split(P, len(P) // 1500 + 1)])
    for _ in range(12):
        X, s, a = _ev(C, q), _ev(C, q, 1, 0), _ev(C, q, 0, 1); R = P - X; n = _unit(np.cross(s, a)); h = (R * n).sum(1); ns = [_ev(C, q, *k) for k in ((2, 0), (1, 1), (0, 2))]; d = lambda x, y: (x * y).sum(1)
        A, B, D = d(s, s) - d(R, ns[0]), d(s, a) - d(R, ns[1]), d(a, a) - d(R, ns[2]); f, g = d(R, s), d(R, a); W = A * D - B * B; mal = (W < .15) | (A < .15); A, B, D = np.where(mal, d(s, s), A), np.where(mal, d(s, a), B), np.where(mal, d(a, a), D); W = A * D - B * B
        q = q + np.clip(np.stack([(D * f - B * g) / W, (A * g - B * f) / W], 1), -3, 3); q = np.clip(q, (S_LIM[0], A_LIM[0]), (S_LIM[1], A_LIM[1]))
    return q, ((P - _ev(C, q)) * normale(q, C)).sum(1) * IN


def epaisseur(q):
    """mm de S a la peau exterieure, au plus court"""
    return np.abs(vers_carte(point(q), "X")[1])


def _cherche(u, a, k, s0, s1):
    """s, a de carte tels que S ait la coordonnee k egale a u et la station a ; dichotomie sur s puis correction de a"""
    u, a = np.broadcast_arrays(np.atleast_1d(np.asarray(u, float)), np.atleast_1d(np.asarray(a, float))); b = a.astype(float).copy()
    for _ in range(5):
        lo, hi = np.full(len(u), float(s0)), np.full(len(u), float(s1)); sg = np.sign(_ev(_CS, np.stack([hi, b], 1))[:, k] - _ev(_CS, np.stack([lo, b], 1))[:, k])
        for _ in range(44): m = (lo + hi) / 2; c = (_ev(_CS, np.stack([m, b], 1))[:, k] - u) * sg > 0; hi, lo = np.where(c, m, hi), np.where(c, lo, m)
        b = b + a - _ev(_CS, np.stack([lo, b], 1))[:, 2]
    return np.stack([lo, b], 1)


def flanc(y, a, cote): return _cherche(y, a, 1, .5 * cote, 76.0 * cote)
def dessus(x, a): return _cherche(x, a, 0, -30.0, 30.0)


def zebre(P, N, oeil, bandes=14):
    """rayures d'un ciel de neons vues dans la surface (0 ou 1, bord adouci) : une cassure de rayure = un pli, une ondulation = une bosse"""
    V = _unit(np.asarray(P) - np.asarray(oeil, float)); R = V - 2 * (V * N).sum(-1, keepdims=True) * N; t = np.arctan2(R[..., 1], np.hypot(R[..., 0], 1e-9)) + .35 * R[..., 2]; return .5 + .5 * np.clip(np.sin(t * bandes) * 6, -1, 1)


# ================================================================== courbes
def _croise(A, B):
    """croisements de deux polylignes de carte : [(i, t, j, w)] ; tri par boites de 24 segments, puis calcul exact"""
    k = 24; bt = lambda Q: (lambda s: (np.minimum.reduceat(np.minimum(Q[:-1], Q[1:]), s), np.maximum.reduceat(np.maximum(Q[:-1], Q[1:]), s), s))(np.arange(0, len(Q) - 1, k)); (a0, a1, sa), (b0, b1, sb) = bt(A), bt(B); I, J = np.nonzero(((a0[:, None] <= b1[None]) & (a1[:, None] >= b0[None])).all(2)); r = np.arange(k); o = []
    for m in range(0, len(I), 400):
        i, j = (sa[I[m:m + 400]][:, None, None] + r[None, :, None]), (sb[J[m:m + 400]][:, None, None] + r[None, None, :]); i, j = np.broadcast_arrays(i, j); g = (i < len(A) - 1) & (j < len(B) - 1); i, j = i[g], j[g]; P, R, q, S = A[i], A[i + 1] - A[i], B[j], B[j + 1] - B[j]
        d = R[:, 0] * S[:, 1] - R[:, 1] * S[:, 0]; d = np.where(np.abs(d) < 1e-15, 1e-15, d); w = q - P; t = (w[:, 0] * S[:, 1] - w[:, 1] * S[:, 0]) / d; u = (w[:, 0] * R[:, 1] - w[:, 1] * R[:, 0]) / d; h = (t >= 0) & (t < 1) & (u >= 0) & (u < 1); o += list(zip(i[h].tolist(), t[h].tolist(), j[h].tolist(), u[h].tolist()))
    return sorted(o)


def dans(q, C):
    """les points de carte q sont-ils dans la boucle C (n, 2) ?"""
    q = _q(q); C = np.asarray(C, float); D = np.roll(C, -1, 0); o = np.zeros(len(q), bool)
    for k in range(0, len(q), 2000):
        p = q[k:k + 2000, None]; c = (C[None, :, 1] > p[..., 1]) != (D[None, :, 1] > p[..., 1]); x = C[:, 0] + (p[..., 1] - C[:, 1]) * (D[:, 0] - C[:, 0]) / np.where(np.abs(D[:, 1] - C[:, 1]) < 1e-15, 1e-15, D[:, 1] - C[:, 1]); o[k:k + 2000] = ((c & (p[..., 0] < x)).sum(1) % 2) == 1
    return o


class Courbe:
    """courbe de la carte, points tous les 0,5 mm environ. Fermee : sens direct, le dehors est a droite. Ouverte : le « dehors » est a droite du sens de parcours."""
    PAS = .5

    def __init__(self, q, ferme=False, nom="", brut=False, coins=()):
        q = np.asarray(q, float); q = q[np.r_[True, np.linalg.norm(np.diff(q, axis=0), axis=1) > 1e-7]]; self.nom, self.ferme, self.coins = nom, ferme, coins
        if ferme and np.linalg.norm(q[0] - q[-1]) < 1e-7: q = q[:-1]
        if ferme and .5 * float((q[:, 0] * np.roll(q[:, 1], -1) - np.roll(q[:, 0], -1) * q[:, 1]).sum()) < 0: q = q[::-1]
        if not brut: q = self._regulier(q)
        self.q = q; P = _ev(_CS, np.r_[q, q[:1]] if ferme else q); self.l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))] * IN; self.longueur_mm = float(self.l[-1])

    def _regulier(self, q):
        Q = np.r_[q, q[:1]] if self.ferme else q; l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(_ev(_CS, Q), axis=0), axis=1))] * IN; n = max(8, int(round(l[-1] / self.PAS))); x = np.linspace(0, l[-1], n + 1); x = x[:-1] if self.ferme else x; return np.stack([np.interp(x, l, Q[:, k]) for k in (0, 1)], 1)

    def _tour(self, l): l = np.atleast_1d(np.asarray(l, float)); return l % self.longueur_mm if self.ferme else np.clip(l, 0, self.longueur_mm)
    def a(self, l): l = self._tour(l); Q = np.r_[self.q, self.q[:1]] if self.ferme else self.q; return np.stack([np.interp(l, self.l, Q[:, k]) for k in (0, 1)], 1)

    def tangente(self, l, h=.6):
        """tangente dans la carte (pouces de carte par mm)"""
        l = np.atleast_1d(np.asarray(l, float)); d = self.a(l + h) - self.a(l - h); return d / (2 * h)

    def normale(self, l, h=.6):
        """carte, longueur 1 pouce sur S, vers le dehors"""
        q, t = self.a(l), self.tangente(l, h); E, F, G = metrique(q); n = np.stack([F * t[:, 0] + G * t[:, 1], -(E * t[:, 0] + F * t[:, 1])], 1); return n / np.sqrt(E * n[:, 0] ** 2 + 2 * F * n[:, 0] * n[:, 1] + G * n[:, 1] ** 2)[:, None]

    def p(self, l, e=0.0): return point(self.a(l), e)

    def stations(self, pas_mm=12.0, angle=3.8, corde_mm=.08, plus=()):
        """abscisses (mm) : pas_mm au plus, moins de `angle` degres et `corde_mm` de fleche entre deux points ; boucle : sans repeter le premier"""
        L = self.longueur_mm; x = np.linspace(0, L, max(16, int(L / .5)) + 1); P = self.p(x); h = 3; i = np.arange(len(x)); n = len(x) - 1
        av, ar = ((i + h) % n, (i - h) % n) if self.ferme else (np.minimum(i + h, n), np.maximum(i - h, 0)); u, v = P[av] - P[i], P[i] - P[ar]; lu, lv = np.linalg.norm(u, axis=1), np.linalg.norm(v, axis=1); c = np.clip((u * v).sum(1) / np.maximum(lu * lv, 1e-12), -1, 1); k = np.arccos(c) / np.maximum((lu + lv) / 2 * IN, 1e-6); k[(lu < 1e-9) | (lv < 1e-9)] = 0
        k = np.maximum(k, 0); g = np.ones(9) / 9; k = np.convolve(np.r_[k[-5:-1], k, k[1:5]] if self.ferme else np.r_[[k[0]] * 4, k, [k[-1]] * 4], g, "valid"); d = np.maximum(np.maximum(1 / pas_mm, k / math.radians(angle)), np.sqrt(k / (8 * corde_mm)))
        w = int(max(3, pas_mm)); m = np.lib.stride_tricks.sliding_window_view(np.r_[d[-w - 1:-1], d, d[1:w + 1]] if self.ferme else np.pad(d, w, mode="edge"), 2 * w + 1).max(1); d = np.minimum(np.maximum(d, m * .5), 1 / .4)      # le pas change en douceur de part et d'autre d'un arrondi
        y = np.r_[0, np.cumsum((d[1:] + d[:-1]) / 2 * np.diff(x))]; n = max(4, int(math.ceil(y[-1] - 1e-6))); s = np.interp(np.linspace(0, y[-1], n + 1), y, x); s = np.unique(np.r_[s, plus]) if len(plus) else s; return s[:-1] if self.ferme else s

    def proche(self, q):
        """(l, d) : abscisse mm du point le plus proche, distance mm sur S, + dehors"""
        q = _q(q); L, D = np.zeros(len(q)), np.zeros(len(q)); pas = 8; R = self.q[::pas]; w = np.arange(-2 * pas, 2 * pas + 1)
        for k in range(0, len(q), 1500):
            p = q[k:k + 1500]; E, F, G = (v[:, None] for v in metrique(p)); f = lambda Z: E * (Z[..., 0] - p[:, :1]) ** 2 + 2 * F * (Z[..., 0] - p[:, :1]) * (Z[..., 1] - p[:, 1:]) + G * (Z[..., 1] - p[:, 1:]) ** 2
            j = f(R[None]).argmin(1)[:, None] * pas + w; j = j % len(self.q) if self.ferme else np.clip(j, 0, len(self.q) - 1); d = f(self.q[j]); m = d.argmin(1); a = np.arange(len(p)); L[k:k + 1500] = self.l[j[a, m]]; D[k:k + 1500] = np.sqrt(d[a, m]) * IN
        g, r, (E, F, G) = self.tangente(L), q - self.a(L), metrique(self.a(L)); sc = lambda x, y: E * x[:, 0] * y[:, 0] + F * (x[:, 0] * y[:, 1] + x[:, 1] * y[:, 0]) + G * x[:, 1] * y[:, 1]; h = np.clip(sc(r, g) / np.maximum(sc(g, g), 1e-12), -.5, .5); D = np.sqrt(np.maximum(D ** 2 - h * h, 0)); L = self._tour(L + h)      # pied exact entre deux points
        n, r = self.normale(L), q - self.a(L); E, F, G = metrique(self.a(L)); c = E * n[:, 0] * r[:, 0] + F * (n[:, 0] * r[:, 1] + n[:, 1] * r[:, 0]) + G * n[:, 1] * r[:, 1]; return L, D * np.where(c >= 0, 1, -1)

    def decale(self, d_mm):
        """courbe parallele a d_mm sur S (+ dehors) ; les boucles nees dans les coins sont coupees"""
        if d_mm == 0: return self
        n = max(1, int(math.ceil(abs(d_mm) / 4))); c = self
        for _ in range(n):
            l = c.l[:-1] if c.ferme else c.l; q = c.q + c.normale(l) * (d_mm / n / IN); c = Courbe(_sans_boucle(q, c.ferme), c.ferme, self.nom)
        return c

    def portion(self, l0, l1):
        L = self.longueur_mm
        if self.ferme and l1 <= l0: l1 += L
        n = max(4, int(round((l1 - l0) / self.PAS))); return Courbe(self.a(np.linspace(l0, l1, n + 1)), False, self.nom)

    def inverse(self):
        """meme courbe ouverte, parcourue dans l'autre sens"""
        return Courbe(self.q[::-1], False, self.nom, brut=True)

    def miroir(self): q = self.q * [-1, 1]; return Courbe(q if self.ferme else q[::-1], self.ferme, self.nom, brut=False)


def _sans_boucle(q, ferme):
    """coupe les petites boucles d'une polyligne qui se recroise (coin rentre)"""
    for _ in range(12):
        Q = np.r_[q, q[:1]] if ferme else q; n = len(Q) - 1; g = 4
        d = np.diff(Q, axis=0); dd = np.diff(np.r_[d, d[:1]] if ferme else d, axis=0)
        if ((d[:-1] * d[1:]).sum(1) > 0).all() and (not ferme or (d[-1] * d[0]).sum() > 0) and n > 40:                # aucun rebroussement : une boucle demanderait un retour en arriere ; verifier seulement au pas de 4
            A = Q[::g] if (n % g == 0) else np.r_[Q[::g], Q[-1:]]; r = [k for k in _croise(A, A) if abs(k[0] - k[2]) > 1 and not (ferme and abs(k[0] - k[2]) >= len(A) - 2)]
            if not r: return q
        r = [k for k in _croise(Q, Q) if k[2] - k[0] > 1 and not (ferme and k[2] - k[0] >= n - 1)]
        if not r: return q
        i, t, j, _ = min(r, key=lambda k: min(k[2] - k[0], n - k[2] + k[0]) if ferme else k[2] - k[0]); X = Q[i] + t * (Q[i + 1] - Q[i]); q = np.r_[Q[: i + 1], [X], Q[j + 1:]] if (not ferme or j - i <= n / 2) else np.r_[[X], Q[i + 1: j + 1]]; q = q[:-1] if ferme and np.linalg.norm(q[0] - q[-1]) < 1e-9 else q
    return q


def _spline(P, n=4000, ferme=False, sigma=0.0):
    """courbe cubique (longueur de corde centripete) par des points de carte, numpy pur : tangentes d'Akima adoucies par un filtre"""
    P = np.asarray(P, float); P = np.r_[P[-3:], P, P[:3]] if ferme else np.r_[[3 * P[0] - 2 * P[1]], [2 * P[0] - P[1]], P, [2 * P[-1] - P[-2]], [3 * P[-1] - 2 * P[-2]]]; k0 = 3 if ferme else 2; t = np.r_[0, np.cumsum(np.maximum(np.linalg.norm(np.diff(P, axis=0), axis=1), 1e-9))]; m = np.diff(P, axis=0) / np.diff(t)[:, None]; w = np.linalg.norm(np.diff(m, axis=0), axis=1) + 1e-6
    T = np.zeros_like(P); T[2:-2] = (w[2:, None] * m[1:-2] + w[:-2, None] * m[2:-1]) / (w[2:] + w[:-2])[:, None]; i0, i1 = k0, len(P) - 1 - k0 + (1 if ferme else 0); T[0], T[1], T[-1], T[-2] = m[0], m[0], m[-1], m[-1]; x = np.linspace(t[i0], t[i1], n + 1); i = np.clip(np.searchsorted(t, x, "right") - 1, i0, i1 - 1); h = (t[i + 1] - t[i])[:, None]; u = ((x - t[i]) / h[:, 0])[:, None]
    Q = (1 + 2 * u) * (1 - u) ** 2 * P[i] + u * (1 - u) ** 2 * h * T[i] + u * u * (3 - 2 * u) * P[i + 1] + u * u * (u - 1) * h * T[i + 1]; Q = Q[:-1] if ferme else Q; return _doux(Q, sigma, ferme) if sigma else Q


def _doux(Q, sigma, ferme):
    """filtre gaussien (sigma en pouces de carte) d'une polyligne a pas presque constant ; bouts gardes"""
    d = np.linalg.norm(np.diff(Q, axis=0), axis=1).mean(); s = sigma / d; k = int(4 * s) + 1; k = min(k, len(Q) - 1); g = np.exp(-.5 * (np.arange(-k, k + 1) / s) ** 2); g /= g.sum(); P = np.r_[Q[-k:], Q, Q[:k]] if ferme else np.r_[2 * Q[:1] - Q[k:0:-1], Q, 2 * Q[-1:] - Q[-2:-k - 2:-1]]; return np.stack([np.convolve(P[:, j], g, "valid") for j in (0, 1)], 1)


def ligne(P, sigma=0.0): return Courbe(_spline(P, sigma=sigma), False)
def boucle(P, sigma=0.0): return Courbe(_spline(P, ferme=True, sigma=sigma), True)


# ------------------------------------------------------------------ courbes communes
_ip = lambda x, t: np.interp(x, *np.array(sorted(t), float).T)
JEU_PORTE = 4.0                                                                       # mm, cahier
A_MONTANT = -151.6                                                                    # joint vertical poste / cabine, derriere la porte pilote (bord arriere de S en a -146,8) et devant F1 et R1
EXT = {"porte_pilote": "pilote", "vitre_porte": "vitre_pilote", "vitre_droite": "vitre_droite", "porte_cabine": "cabine", "issue": "issue"}
OUV = {"vitre_porte": 22.0, "vitre_droite": 18.0, "F1": 30.0, "R1": 26.0, "F2": 33.0, "F3": 33.0, "R2": 33.0, "R3": 33.0, "R4": 33.0}          # mm sur S entre le bord de la glace et le bord de l'ouverture dans la garniture (REFERENCES : ebrasement d'environ 45 mm vu de face)
QUOI = {"porte_pilote": "tour interieur de la porte pilote, axe du joint de 4 mm", "vitre_porte": "ouverture de la garniture autour de la glace de porte", "vitre_droite": "ouverture autour de la glace laterale droite", "pare_brise_g": "ouverture autour du pare-brise gauche", "pare_brise_d": "ouverture autour du pare-brise droit",
        "porte_cabine": "tour interieur de la porte de cabine", "issue": "tour interieur de l'issue de secours", "panneau_superieur": "pied du coffret superieur sur S (x +-12,2 ; bord avant du bloc de plafond de `coque`, bord arriere droit juste devant les deux trappes a oxygene) ; sa face vue : y_coffret(x, a)", "arche": "arche entre cabine et soute arriere, d'un plancher a l'autre", "joint_plafond": "joint en travers entre plafond du poste et plafond de cabine (a = -171, debut du panneau central de cabine)", "avant_g": "limite avant cachee des panneaux du poste, derriere la planche (a = -111,8)", "avant_d": "la meme a droite",
        **{n: "ouverture de la garniture autour du hublot %s" % n for n in ("F1", "F2", "F3", "R1", "R2", "R3", "R4")}, **{"masque_" + c: "bord du trou de la grande coupe du masque a oxygene (172 x 128 mm)" for c in "gd"}, **{"boite_masque_" + c: "bord du trou de la petite boite du tuyau de masque" for c in "gd"},
        **{"montant_arriere_" + c: "joint vertical entre poste et cabine, du plancher a la limite de plafond" for c in "gd"}, **{"plafond_" + c: "limite plafond / paroi, du pare-brise au fond de cabine" for c in "gd"}, **{"ceinture_" + c: "limite haut clair / bas fonce, de la planche au fond" for c in "gd"}, **{"bas_paroi_" + c: "pied de paroi sur le plancher (y -15,6)" for c in "gd"}, **{"casquette_" + c: "contact de la casquette puis de la planche avec S ; devant, S est cachee" for c in "gd"}}
NOMS = list(QUOI); _MEMO = {}


def verre(nom):
    """contour exterieur de l'ouverture"""
    k = "verre_" + nom
    if k not in _MEMO: _MEMO[k] = Courbe(_T["c_" + EXT.get(nom, nom)], True, k)
    return _MEMO[k]


def _bords_porte(q, T):
    """boucle exterieure q decalee dans la carte d'une distance (pouces) donnee par T = [((s, a), e)...], lissee le long du tour"""
    n = len(q); d = np.roll(q, -1, 0) - np.roll(q, 1, 0); d /= np.linalg.norm(d, axis=1)[:, None]; i = np.array([int(((q - np.array(p)) ** 2).sum(1).argmin()) for p, _ in T]); o = np.argsort(i); e = np.array([v for _, v in T], float)[o]; i = i[o]; x = np.r_[i[-1] - n, i, i[0] + n]; y = np.r_[e[-1], e, e[0]]; v = np.interp(np.arange(n), x, y)
    l = np.linalg.norm(np.roll(q, -1, 0) - q, axis=1).mean(); s = 1.1 / l; k = int(3.5 * s); g = np.exp(-.5 * (np.arange(-k, k + 1) / s) ** 2); g /= g.sum(); v = np.convolve(np.r_[v[-k:], v, v[:k]], g, "valid"); Q = _sans_boucle(q + np.stack([d[:, 1], -d[:, 0]], 1) * v[:, None], True); return _doux(Courbe(Q, True).q, .35, True)


def _y_ceinture(a): return _ip(a, [(-262, 8.6), (-246, 8.9), (-219.6, 9.35), (-193.8, 9.45), (-170, 9.75), (-151.6, 10.3), (-140, 10.40), (-137, 10.41), (-136, 10.385), (-135, 10.30), (-134, 10.17), (-133, 10.02), (-132, 9.88), (-130, 9.60), (-124.7, 8.88), (-120, 8.25), (-116.6, 7.8), (-110, 7.0), (-96, 5.4)])      # cabine : mesure N960MR (y 9,0 a 9,7) ; poste : un seul coude arrondi puis une droite, releve sur p14 et N964BL (retour du 28/12, trait orange ; retours_copie8/rebord/ceinture.py)
def _x_plafond(a): return _ip(a, [(-268, 8.3), (-231, 8.4), (-217, 9.0), (-184, 9.4), (-171, 9.8), (-160, 10.6), (-150, 11.8), (-140, 13.2), (-131, 13.7), (-126, 13.8), (-120, 13.8)])
def _dc(q, d): c = Courbe(q, True); return c.decale(d)


def _calcule(nom):
    if nom.endswith("_d") and nom != "pare_brise_d": c = C(nom[:-2] + "_g").miroir(); return c
    if nom in ("F1", "R1"):        # haut ramene pres de la glace : la boite du tuyau de masque, qui garde sa place, n'en est qu'a 7 mm (F1) et 10 mm (R1)
        c = verre(nom).decale(OUV[nom]); s = np.abs(c.q[:, 0]); h = np.clip((s.max() - s) / (s.max() - s.min()), 0, 1); return Courbe(_doux(c.q + np.stack([np.sign(c.q[:, 0]) * (OUV[nom] - {"F1": 2.0, "R1": 5.0}[nom]) / IN * h * h * h * 1.12, np.zeros(len(s))], 1), .3, True), True)
    if nom in OUV: return verre(nom).decale(OUV[nom])
    if nom == "porte_pilote":      # bord exterieur de la carte + ecart ; ecarts bornes par la course de la porte (voir degagement)
        q = verre(nom).q; T = [((33, -114.2), -.80), ((41, -114.2), -.80), ((50, -114.2), -.80), ((56, -116.6), -.62), ((60, -122), -.40), ((61, -128), -.32), ((57.6, -139), -.42), ((52, -143), -.46), ((44, -146), -.46), ((36, -146.4), -.50), ((28, -146.4), -.52), ((25.7, -145.7), -.34), ((24.3, -144.6), .25), ((23.6, -142.8), .60), ((22.6, -139), .85), ((22.2, -134.5), .80), ((22.6, -131.6), .60), ((25, -125.5), .50), ((27.6, -120), .50), ((29.0, -117.2), .35), ((30.6, -114.8), -.10), ((31.6, -114.3), -.60)]; return Courbe(_bords_porte(q, T), True)      # montant oblique : 50 mm seulement entre la tole de porte et la glace du pare-brise
    if nom == "porte_cabine":
        q = verre(nom).q; T = [((12.6, -199), -.75), ((12.6, -218), -.70), ((12.6, -238), -.75), ((15, -240.8), -1.35), ((20, -240.5), -1.70), ((40, -239), -1.70), ((66, -239.2), -1.70), ((71, -237), -1.70), ((71, -199), -1.70), ((66, -195.8), -1.70), ((40, -196.2), -1.70), ((20, -196.9), -1.70), ((15, -197), -1.50)]; return Courbe(_bords_porte(q, T), True)
    if nom == "issue":             # + 0,8 po ; + 1,6 de plus en haut : le panneau bascule par le haut (pieces_fus_vitrage.coupe_garniture_issue)
        q = Courbe(verre(nom).decale(20.0).q, True).q; s = np.abs(q[:, 0]); h = np.clip((s.max() - s) / (s.max() - s.min()), 0, 1); return Courbe(_doux(q + np.stack([1.6 * h * h * h, np.zeros(len(q))], 1), .3, True), True)
    if nom == "pare_brise_g":      # 20 mm de garniture au-dela de la glace ; 7 au montant central ; 9 le long du montant oblique, qui n'a que 50 mm
        return Courbe(_bords_porte(verre(nom).q, [((1.5, -99), .28), ((1.5, -119), .28), ((2.8, -121.9), .45), ((6, -122.2), .75), ((12, -124.3), .75), ((17, -127.7), .60), ((20.0, -128.6), .45), ((22.5, -127), .35), ((25, -120), .35), ((27, -114), .35), ((28, -109.5), .55), ((26, -103), .8), ((20, -99.5), .8), ((10, -97.3), .8), ((3.0, -96.7), .6)]), True)
    if nom == "pare_brise_d": return C("pare_brise_g").miroir()
    if nom == "plafond_g": a = np.arange(-268, -121.9, 1.); return Courbe(_doux(_spline(dessus(_x_plafond(a), a)), 1.5, False))
    if nom == "ceinture_g": a = np.arange(-262, -95.9, 1.); return Courbe(_doux(_spline(flanc(_y_ceinture(a), a, 1)), 1.8, False))
    if nom == "bas_paroi_g": a = np.arange(-262, -95.9, 2.); return Courbe(_spline(flanc(np.full(len(a), -15.6), a, 1)))
    if nom == "montant_arriere_g": s = np.arange(float(dessus(9.0, A_MONTANT)[0, 0]), float(flanc(-15.6, A_MONTANT, 1)[0, 0]) + 1.5, 1.); return Courbe(_spline(np.stack([s, np.full(len(s), A_MONTANT)], 1)))
    if nom == "arche": s = np.arange(-68., 68.1, 1.); return Courbe(_spline(np.stack([s, _ip(np.abs(s), [(0, -242.6), (18, -242.2), (30, -241.6), (44, -241.6), (68, -242.6)])], 1), sigma=2.5))
    if nom == "joint_plafond": return Courbe(np.stack([np.linspace(-24, 24, 500), np.full(500, -171.0)], 1))
    if nom == "avant_g": return Courbe(np.stack([np.linspace(22, 74, 500), np.full(500, -111.8)], 1))
    if nom == "casquette_g": return ligne([(13.0, -104.0), (15.0, -104.55), (17.0, -105.05), (19.0, -105.95), (20.5, -107.1), (22.0, -108.7), (23.0, -110.4), (24.0, -112.5), (25.0, -114.8), (26.0, -116.4), (27.0, -117.2), (28.3, -117.4), (29.8, -116.7), (31.0, -115.6), (32.5, -114.9), (35, -114.6), (38, -114.55), (42, -114.6), (46, -115.0), (50, -115.3), (56, -115.6), (62, -115.6)], .35)      # releve sur le nuage de points de COCKPIT_COQUE, +- 0,3 po
    if nom in ("masque_g", "boite_masque_g"):
        o = flanc(27.4, -150.9, 1)[0]; w = np.linspace(0, 2 * np.pi, 361)[:-1]
        if nom == "masque_g": uv = np.stack([86 * np.cos(w), 64 * np.sin(w)], 1)
        else: r, l, h = 14., 46., 34.; uv = np.concatenate([np.stack([cx + r * np.cos(t), cy + r * np.sin(t)], 1) for cx, cy, t0 in ((l - r, h - r, 0), (-l + r, h - r, 90), (-l + r, -h + r, 180), (l - r, -h + r, 270)) for t in [np.radians(np.linspace(t0, t0 + 90, 24))]]) + [206, 0]
        return Courbe(_etale(o, uv), True)
    if nom == "panneau_superieur":
        r, X, ap0, CB = 1.7, 12.2, -129.0, .01798; w = np.linspace(0, math.pi / 2, 40); x = np.r_[np.linspace(0, X - r, 60)[:-1], X - r + r * np.sin(w)]; ap = np.r_[np.full(59, ap0), ap0 - r + r * np.cos(w)]; x2 = np.linspace(X, 0, 60); x, a = np.r_[x, np.full(38, X), x2], np.r_[ap - CB * x * x, np.linspace(ap[-1] - CB * X * X, -136.72, 40)[1:-1], np.full(60, -136.72)]; q = dessus(x, a); return Courbe(_doux(Courbe(np.r_[q, q[-2:0:-1] * [-1, 1]], True).q, .45, True), True)
    raise KeyError("courbe inconnue : %s ; voir peau.NOMS" % nom)


def _etale(o, uv):
    """points (u vers la queue, v vers le haut, mm sur S) autour du point de carte o -> carte ; u d'abord, puis v par petits pas le long des lignes a = cste"""
    uv = np.asarray(uv, float); q = np.repeat(np.asarray(o, float)[None], len(uv), 0); n = 24; c = np.sign(o[0]) or 1.
    for k in range(n): E, F, G = metrique(q); q = q + np.stack([np.zeros(len(uv)), -uv[:, 0] / n / IN / np.sqrt(G)], 1)
    for k in range(n): E, F, G = metrique(q); q = q + np.stack([-c * uv[:, 1] / n / IN / np.sqrt(E), np.zeros(len(uv))], 1)
    return q


def C(nom):
    """courbe commune"""
    if isinstance(nom, Courbe): return nom
    if nom not in _MEMO: c = _calcule(nom); c.nom = nom; _MEMO[nom] = c
    return _MEMO[nom]


def bord(nom, cote, jeu_mm=JEU_PORTE):
    """bord d'une piece le long d'une courbe FERMEE : la courbe reculee de jeu/2 ; "dedans" : la piece est a l'interieur de la boucle"""
    assert cote in ("dedans", "dehors"), cote; c = C(nom); assert c.ferme, "bord() veut une courbe fermee ; pour une courbe ouverte : contour()"; return c.decale(-jeu_mm / 2 if cote == "dedans" else jeu_mm / 2)


def trou_plafond(nom, e_mm=0.0):
    """contour d'un accessoire de plafond, projete sur S"""
    d = json.load(open(T_ + "cockpit_d/zones/plafond/sortie/ouvertures.json", encoding="utf-8"))["trous"][nom]["contour"]; c = Courbe(vers_carte(np.array(d))[0], True, nom); return c.decale(e_mm) if e_mm else c


def y_coffret(x, a):
    """hauteur de la face vue du bloc de plafond de `coque` (panneau superieur compris) : le coffret a refaire descend de S jusque-la"""
    x = np.asarray(x, float); ap = np.asarray(a, float) + .01798 * x * x; T8 = math.tan(math.radians(36.8)); y = np.full(np.broadcast(x, ap).shape, 32.45); y = np.where(ap > -136.5, 32.45 - .908 * ((ap + 136.5) / 3.67) ** 2, y); y = np.where(ap > -132.83, 30.111 - (ap + 130.913) * T8, y); B = np.array([(-130.806, 30.031), (-130.4, 29.80), (-130.0, 29.72), (-129.4, 29.72), (-128.8, 29.82)]).T; y = np.where(ap > -130.806, np.interp(ap, *B), y); return y - np.interp(ap, [-136.5, -132.83], [.0080, .00883]) * x * x


# ------------------------------------------------------------------ contour compose
def contour(cotes, dedans, jeu_mm=0.0, coins_mm=5.0):
    """contour ferme qui suit successivement les courbes `cotes` ; dedans = un point de carte dans la piece. Rend une Courbe fermee deja reculee (ne pas repasser par bord())."""
    dd = np.asarray(dedans, float); L = []
    for k in cotes:
        via = None
        if isinstance(k, tuple): k, via = k
        c = C(k); d = float(c.proche(dd)[1][0]); L.append((c.decale(math.copysign(jeu_mm / 2, d)) if jeu_mm else c, via, math.copysign(1.0, d)))
    n = len(L); X = []
    for i in range(n):                                                                # croisement du cote i avec le suivant
        A, B = L[i][0], L[(i + 1) % n][0]; f = lambda c: np.r_[c.q, c.q[:1]] if c.ferme else c.q; a, b = f(A), f(B); r = _croise(a, b)
        if not r: raise ValueError("contour : %s et %s ne se croisent pas ; prolonger l'une d'elles ou ajouter un cote" % (A.nom, B.nom))
        X.append([(float(A.l[i_] + t * (A.l[i_ + 1] - A.l[i_])), float(B.l[j] + w * (B.l[j + 1] - B.l[j])), a[i_] + t * (a[i_ + 1] - a[i_])) for i_, t, j, w in r])
    ch = [None] * n
    for i in range(n):                                                                # plusieurs croisements : le plus proche des points de passage donnes, sinon du point interieur
        ref = [np.asarray(v, float) for v in (L[i][1], L[(i + 1) % n][1]) if v is not None] or [dd]; ch[i] = min(X[i], key=lambda x: sum(np.linalg.norm(x[2] - r) for r in ref)) if len(X[i]) > 1 else X[i][0]
    if n == 2 and len(X[0]) >= 2: ch[1] = max(X[1], key=lambda x: np.linalg.norm(x[2] - ch[0][2]))
    P = []
    for i in range(n):
        c, via, _ = L[i]; l0, l1 = ch[i - 1][1], ch[i][0]
        if c.ferme:
            u, v = c.portion(l0, l1), c.portion(l1, l0)
            if via is not None: w = float(c.proche(np.asarray(via, float))[0][0]); ok = (w - l0) % c.longueur_mm < (l1 - l0) % c.longueur_mm
            else: ok = u.longueur_mm <= v.longueur_mm
            P.append(u if ok else v.inverse())
        else: P.append(c.portion(l0, l1) if l1 > l0 else c.portion(l1, l0).inverse())
    q, co = _conges(P, coins_mm); return Courbe(q, True, "+".join(str(getattr(L[i][0], "nom", "")) for i in range(n)), coins=co)


def _conges(P, r_mm):
    """morceaux ouverts mis bout a bout, coins remplaces par des arcs de rayon r_mm sur S (coin sortant ou rentrant)"""
    n = len(P); r = np.broadcast_to(np.asarray(r_mm, float), (n,)); d0, d1, arcs = [0.0] * n, [p.longueur_mm for p in P], [None] * n; co = []
    sens = np.concatenate([p.q[:-1] for p in P]); aire = .5 * float((sens[:, 0] * np.roll(sens[:, 1], -1) - np.roll(sens[:, 0], -1) * sens[:, 1]).sum()); sg = 1.0 if aire > 0 else -1.0
    for i in range(n):
        A, B = P[i], P[(i + 1) % n]; o = A.q[-1]; co.append(o); t0, t1 = A.tangente(A.longueur_mm - .7)[0], B.tangente(.7)[0]; cr = (t0[0] * t1[1] - t0[1] * t1[0]) * sg
        E, F, G = (float(v[0]) for v in metrique(o)); M = np.linalg.cholesky(np.array([[E, F], [F, G]])).T; u0, u1 = _unit(M @ t0), _unit(M @ t1); an = math.degrees(math.acos(np.clip(u0 @ u1, -1, 1)))
        if an < 4 or r[i] <= 0: continue
        s = -sg if cr > 0 else sg                                                     # cote du centre, compte vers la droite du parcours
        oa, ob = A.decale(s * r[i]), B.decale(s * r[i]); f = lambda q: (np.r_[q, q[-1:] + (q[-1:] - q[-4:-3]) * 40]); g = lambda q: (np.r_[q[:1] + (q[:1] - q[3:4]) * 40, q]); a_, b_ = f(oa.q[-min(len(oa.q), 400):]), g(ob.q[:400]); x = _croise(a_, b_)
        if not x: raise ValueError("coin %d : un arc de %.1f mm ne tient pas entre ces deux bords" % (i, r[i]))
        k = min(x, key=lambda k: np.linalg.norm(a_[k[0]] - o)); c = a_[k[0]] + k[1] * (a_[k[0] + 1] - a_[k[0]]); la, lb = float(A.proche(c)[0][0]), float(B.proche(c)[0][0]); d1[i], d0[(i + 1) % n] = min(la, A.longueur_mm), lb
        m = np.linalg.inv(M); va, vb = M @ (A.a(la)[0] - c), M @ (B.a(lb)[0] - c); wa, wb = math.atan2(va[1], va[0]), math.atan2(vb[1], vb[0]); dw = (wb - wa + math.pi) % (2 * math.pi) - math.pi; h = np.linspace(0, 1, 40); R = np.hypot(*va) * (1 - h) + np.hypot(*vb) * h; arcs[i] = c + (np.stack([R * np.cos(wa + dw * h), R * np.sin(wa + dw * h)], 1) @ m.T)
    Q = []
    for i in range(n):
        if d1[i] - d0[i] < 1: raise ValueError("cote %d trop court pour ses deux arrondis" % i)
        Q.append(P[i].a(np.linspace(d0[i], d1[i], max(4, int((d1[i] - d0[i]) / .5))))[:None if arcs[i] is None else -1])
        if arcs[i] is not None: Q.append(arcs[i][:-1])
    return np.concatenate(Q), np.array(co)


DECOUPES = {"poste_haut_g": "montant et entourage haut de la porte, du pare-brise au joint arriere, au-dessus de la ceinture", "poste_bas_g": "entourage bas de la porte pilote, jusqu'au plancher", "poste_haut_d": "paroi droite du poste au-dessus de la ceinture, percee de la vitre droite", "poste_bas_d": "paroi droite du poste sous la ceinture",
            "cabine_haut_g": "haut de paroi de cabine gauche (F1, F2), contourne la porte de cabine", "cabine_haut_d": "haut de paroi de cabine droite (R1, R3, R4), contourne l'issue", "cabine_bas_g": "bas de paroi gauche devant la porte de cabine", "cabine_bas_ar_g": "bas de paroi gauche derriere la porte de cabine", "cabine_bas_d": "bas de paroi droite, contourne l'issue", "plafond_poste": "plafond du poste, du pare-brise au joint en travers, perce du coffret et des accessoires", "plafond_cabine": "plafond de cabine",
            "porte_haut": "garniture de porte pilote au-dessus de la ceinture, percee de la vitre", "porte_bas": "garniture de porte pilote sous la ceinture", "porte_cabine": "garniture de la porte de cabine, en un morceau", "issue": "garniture de l'issue de secours, en un morceau"}


def decoupe(nom, jeu_mm=1.5, coins_mm=5.0):
    """decoupe officielle de S en panneaux : (boucle exterieure, [trous]), prete pour panneau(). Les jeux de porte (4 mm) y sont deja ; jeu_mm est celui des joints fixes. Les quinze panneaux de K.DECOUPES couvrent S sans vide ni recouvrement."""
    g = nom.endswith("_g"); c = 1 if g else -1; x = "_g" if g else "_d"; V = lambda s, a: (c * s, a)
    def ct(L, d, co=coins_mm): return contour([(k if isinstance(k, tuple) else (k, None)) for k in L], d, jeu_mm, co)
    P = C("porte_pilote").decale((JEU_PORTE - jeu_mm) / 2); Q = C("porte_cabine").decale((JEU_PORTE - jeu_mm) / 2); I = C("issue").decale((JEU_PORTE - jeu_mm) / 2)      # contour() reculera encore de jeu_mm / 2
    mo, ma, pl, ce, ba, av, pb = ("montant_arriere" + x), ("masque" + x), ("plafond" + x), ("ceinture" + x), ("bas_paroi" + x), ("avant" + x), ("pare_brise" + x)
    if nom in ("poste_haut_g", "poste_haut_d"):
        L = [(mo, V(30, -151.6)), (ma, V(23, -147.5)), (mo, V(15, -151.6)), pl, (pb, V(20, -128.8)), av]; return (ct(L + [(ce, V(37.5, -112.5)), (P, (24, -130)), (ce, (42, -149))], V(20.5, -140)), []) if g else (ct(L + [ce], V(20.5, -140)), [C("vitre_droite")])
    if nom == "poste_bas_g": return ct([(mo, (55, -151.6)), (ce, (42, -149)), (P, (60, -128)), (ce, (37.5, -112.5)), av, ba], (64, -125)), []
    if nom == "poste_bas_d": return ct([mo, ce, av, ba], (-52, -130)), []
    if nom == "cabine_haut_g": return ct([(mo, (15, -151.6)), (ma, (23, -154.2)), (mo, (30, -151.6)), (ce, (42, -170)), (Q, (12.9, -218)), (ce, (39, -240.6)), "arche", pl], (30, -172)), [C("F1"), C("F2"), C("boite_masque_g")]
    if nom == "cabine_haut_d": return ct([(mo, (-15, -151.6)), (ma, (-23, -154.2)), (mo, (-30, -151.6)), (ce, (-42, -160)), (I, (-15, -182)), (ce, (-41, -215)), "arche", pl], (-30, -198)), [C("R1"), C("R3"), C("R4"), C("boite_masque_d")]
    if nom == "cabine_bas_g": return ct([mo, ce, Q, ba], (55, -175)), []
    if nom == "cabine_bas_ar_g": return ct([(ce, (39, -241.2)), "arche", (ba, (66, -241.2)), (Q, (55, -240))], (55, -241)), []
    if nom == "cabine_bas_d": return ct([mo, (ce, (-42, -160)), (I, (-45.5, -182)), (ce, (-41, -215)), "arche", ba], (-55, -182)), []
    if nom == "plafond_poste": return ct(["plafond_g", "joint_plafond", "plafond_d", ("pare_brise_d", (-10, -121)), ligne([(-6, -119), (0, -119), (6, -119)]), ("pare_brise_g", (10, -121))], (0, -145)), [C("panneau_superieur").decale(jeu_mm / 2)] + [trou_plafond(k) for k in ("SUP_030_G", "SUP_030_D", "SUP_033", "NOIR_2", "SUP_027", "SUP_026", "SUP_024", "SUP_025", "SUP_028", "SUP_029")]
    if nom == "plafond_cabine": return ct(["plafond_g", "arche", "plafond_d", "joint_plafond"], (0, -200)), []
    if nom in ("porte_haut", "porte_bas"): R = C("porte_pilote").decale(-(JEU_PORTE - jeu_mm) / 2); h = nom == "porte_haut"; return ct([(R, (24, -130) if h else (60, -128)), "ceinture_g"], (32, -145.0) if h else (50, -130)), [C("vitre_porte")] if h else []
    if nom == "porte_cabine": return bord("porte_cabine", "dedans"), [C("F3")]
    if nom == "issue": return bord("issue", "dedans"), [C("R2")]
    raise KeyError("decoupe inconnue : %s ; voir peau.DECOUPES" % nom)


# ================================================================== mailles
class Maille:
    def __init__(self, V, N, F, UV, T="face"):
        self.V, self.N, self.UV = np.asarray(V, float).reshape(-1, 3), np.asarray(N, float).reshape(-1, 3), np.asarray(UV, float).reshape(-1, 2); self.F = np.asarray(F, int).reshape(-1, 4); self.T = np.array([T] * len(self.F), dtype=object) if isinstance(T, str) else np.asarray(T, dtype=object); assert len(self.T) == len(self.F) and len(self.V) == len(self.N) == len(self.UV)

    def __add__(self, o):
        if o == 0: return self
        n = len(self.V); G = np.where(o.F >= 0, o.F + n, -1); return Maille(np.r_[self.V, o.V], np.r_[self.N, o.N], np.r_[self.F, G], np.r_[self.UV, o.UV], np.r_[self.T, o.T])
    __radd__ = __add__

    @property
    def nb(self): return int((self.F[:, 3] >= 0).sum() + len(self.F))                  # triangles
    def triangles(self): g = self.F[:, 3] >= 0; return np.r_[self.F[:, :3], self.F[g][:, [0, 2, 3]]]
    def etiquette(self, t): return Maille(self.V, self.N, self.F, self.UV, t)
    def garde(self, *t): g = np.isin(self.T.astype(str), t); return self._extrait(g)
    def _extrait(self, g): F = self.F[g]; u, inv = np.unique(F, return_inverse=True); inv = inv.reshape(F.shape); k = 1 if len(u) and u[0] < 0 else 0; u = u[k:]; return Maille(self.V[u], self.N[u], np.where(F >= 0, inv - k, -1), self.UV[u], self.T[g])
    def retourne(self): F = np.where((self.F[:, 3:] >= 0), self.F[:, [0, 3, 2, 1]], np.c_[self.F[:, [0, 2, 1]], self.F[:, 3]]); return Maille(self.V, -self.N, F, self.UV, self.T)
    def miroir(self): m = self.retourne(); return Maille(self.V * [-1, 1, 1], self.N * [-1, 1, 1], m.F, self.UV * [-1, 1], self.T)      # u change de signe : une inscription reste lisible
    def modele(self): return self.V * .0254, self.N
    def blender(self): return np.stack([self.V[:, 0], -self.V[:, 2], self.V[:, 1]], 1) * .0254, np.stack([self.N[:, 0], -self.N[:, 2], self.N[:, 1]], 1)


def vers_blender(m, nom, matieres=None, motif_mm=1000.0):
    """objet Blender (repere (x, -z, y), metres), normales exactes ; matieres = {etiquette: nom de matiere} ; UV divisees par motif_mm"""
    import bpy
    V, N = m.blender(); me = bpy.data.meshes.new(nom); me.from_pydata(V.tolist(), [], [[int(i) for i in f if i >= 0] for f in m.F]); u = me.uv_layers.new(name="UVMap"); ix = np.concatenate([[i for i in f if i >= 0] for f in m.F]).astype(int); u.data.foreach_set("uv", (m.UV[ix] / motif_mm).astype(np.float32).ravel()); L = sorted(set(m.T.astype(str)))
    for t in L: n = (matieres or {}).get(t, t); me.materials.append(bpy.data.materials.get(n) or bpy.data.materials.new(n))
    me.polygons.foreach_set("material_index", np.array([L.index(t) for t in m.T.astype(str)], np.int32)); me.polygons.foreach_set("use_smooth", np.ones(len(m.F), bool)); me.update(); me.normals_split_custom_set(N[ix].tolist()); o = bpy.data.objects.new(nom, me); bpy.context.scene.collection.objects.link(o); return o


def _pose(q, e, relief):
    """points et normales de S + (e + relief) ; normales de la surface en relief par differences sur S"""
    q = _q(q); e = np.broadcast_to(np.asarray(e, float), (len(q),))
    if relief is None: return point(q, e), normale(q)
    h = .015; f = lambda Q: point(Q, np.asarray(relief(Q), float)); u, v = f(q + [h, 0]) - f(q - [h, 0]), f(q + [0, h]) - f(q - [0, h]); n = _unit(np.cross(u, v)); return f(q) + n * (e[:, None] / IN), n


_LU = None


def uv(q, q0):
    """developpement de S en mm autour de q0 : u vers le nez et v vers le haut a gauche ; a droite u vers la queue (jamais en miroir)"""
    global _LU
    if _LU is None:
        s, a = np.arange(-78, 78.01, .5), np.arange(-282, -87.9, .5); Q = np.stack(np.meshgrid(s, a, indexing="ij"), -1); E, F, G = metrique(Q.reshape(-1, 2)); f = lambda x: np.sqrt(x).reshape(Q.shape[:2]); A, B = f(E), f(G); I = lambda M, ax: np.insert(np.cumsum((np.take(M, range(1, M.shape[ax]), ax) + np.take(M, range(0, M.shape[ax] - 1), ax)) / 2, ax), 0, 0, ax) * .5; _LU = (s, a, I(A, 0), I(B, 1))
    s, a, Ls, La = _LU; q, q0 = _q(q), np.asarray(q0, float)

    def b(M, p): x, y = np.clip((p[:, 0] - s[0]) * 2, 0, len(s) - 1.001), np.clip((p[:, 1] - a[0]) * 2, 0, len(a) - 1.001); i, j = x.astype(int), y.astype(int); f, g = x - i, y - j; return (M[i, j] * (1 - g) + M[i, j + 1] * g) * (1 - f) + (M[i + 1, j] * (1 - g) + M[i + 1, j + 1] * g) * f
    r = lambda p, k, v: np.stack([p[:, 0], np.full(len(p), v)], 1) if k else np.stack([np.full(len(p), v), p[:, 1]], 1); c = 1. if q0[0] >= 0 else -1.
    return np.stack([c * (b(La, q) - b(La, r(q, 1, q0[1]))), -c * (b(Ls, q) - b(Ls, r(q, 0, q0[0])))], 1) * IN


def densite(m):
    """(plus petit, plus grand, centiles 2 et 98 confondus en un quadruplet) mm d'UV par mm reel, dans la pire direction de chaque face"""
    t = m.triangles(); P, U = m.V[t] * IN, m.UV[t]; e1, e2 = P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]; x = _unit(e1); n = np.cross(e1, e2); g = np.linalg.norm(n, axis=1) > 1e-3; y = _unit(np.cross(n, x)); A = np.stack([np.stack([(e1 * x).sum(1), (e2 * x).sum(1)], 1), np.stack([(e1 * y).sum(1), (e2 * y).sum(1)], 1)], 1)[g]; B = np.stack([U[:, 1] - U[:, 0], U[:, 2] - U[:, 0]], 2)[g]; s = np.linalg.svd(B @ np.linalg.inv(A), compute_uv=False); w = np.linalg.norm(n, axis=1)[g]
    def cent(v, p): o = np.argsort(v); c = np.cumsum(w[o]) / w.sum(); return float(v[o][min(np.searchsorted(c, p), len(o) - 1)])
    return cent(s[:, 1], .0), cent(s[:, 0], 1.), cent(s[:, 1], .02), cent(s[:, 0], .98)


def detend(m, tours=60, tenir=0.0):
    """UV rendues aussi rigides que possible (densite constante) sans toucher au maillage ; a faire sur la maille finie, avant de poser une inscription"""
    t = m.triangles(); P = m.V[t] * IN; x = _unit(P[:, 1] - P[:, 0]); n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); y = _unit(np.cross(n, x)); L = np.stack([((P - P[:, :1]) * x[:, None]).sum(2), ((P - P[:, :1]) * y[:, None]).sum(2)], 2); nv = len(m.V); W = []
    for k in range(3):
        a, b, c = L[:, k], L[:, (k + 1) % 3], L[:, (k + 2) % 3]; u, v = a - c, b - c; W.append(np.clip((u * v).sum(1) / np.maximum(np.abs(u[:, 0] * v[:, 1] - u[:, 1] * v[:, 0]), 1e-9), .02, 20) / 2)
    I = np.concatenate([t[:, k] for k in range(3)]); J = np.concatenate([t[:, (k + 1) % 3] for k in range(3)]); w = np.concatenate(W); D = np.bincount(I, w, nv) + np.bincount(J, w, nv) + 1e-9; E = np.concatenate([L[:, k] - L[:, (k + 1) % 3] for k in range(3)]); f = np.tile(np.arange(len(t)), 3); U = m.UV.copy()
    lap = lambda X: D[:, None] * X - np.stack([np.bincount(I, w * X[J, k], nv) + np.bincount(J, w * X[I, k], nv) for k in (0, 1)], 1)
    for _ in range(tours):
        d = U[I] - U[J]; c = np.zeros((len(t), 2)); s = w * (d * E).sum(1); c[:, 0] = np.bincount(f, s, len(t)); c[:, 1] = np.bincount(f, w * (d[:, 1] * E[:, 0] - d[:, 0] * E[:, 1]), len(t)); c = _unit(c)[f]; R = np.stack([c[:, 0] * E[:, 0] - c[:, 1] * E[:, 1], c[:, 1] * E[:, 0] + c[:, 0] * E[:, 1]], 1) * w[:, None]
        b = np.stack([np.bincount(I, R[:, k], nv) - np.bincount(J, R[:, k], nv) for k in (0, 1)], 1); r = b - lap(U); z = r / D[:, None]; p = z.copy(); rz = (r * z).sum(0)
        for _ in range(60):
            q = lap(p); al = rz / np.maximum((p * q).sum(0), 1e-12); U = U + al * p; r = r - al * q
            if np.abs(r).max() < 1e-5: break
            z = r / D[:, None]; n_ = (r * z).sum(0); p = z + p * n_ / np.maximum(rz, 1e-18); rz = n_
    U += m.UV.mean(0) - U.mean(0); return Maille(m.V, m.N, m.F, U, m.T)


# ------------------------------------------------------------------ triangulation contrainte (numpy pur)
def _delaunay(P):
    """Bowyer-Watson ; critere du cercle par determinant en coordonnees relatives au point ajoute : tient avec des points presque alignes"""
    n = len(P); P = P - P.mean(0); R = max(np.ptp(P, 0).max(), 1e-6) * 60; Q = np.r_[P, R * np.array([[0, 2.], [-1.8, -1.], [1.8, -1.]])]; T = np.array([[n, n + 1, n + 2]])
    for i in np.lexsort((P[:, 1], P[:, 0])):
        d = Q[T] - Q[i]; s = (d * d).sum(2); a, b, c = d[:, 0], d[:, 1], d[:, 2]; ab, bc, ca = a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0], b[:, 0] * c[:, 1] - b[:, 1] * c[:, 0], c[:, 0] * a[:, 1] - c[:, 1] * a[:, 0]; m = s[:, 0] * bc + s[:, 1] * ca + s[:, 2] * ab > 0
        while True:
            B = T[m]; e = np.concatenate([B[:, [0, 1]], B[:, [1, 2]], B[:, [2, 0]]]); s_ = set(map(tuple, e.tolist())); e = np.array([k for k in s_ if (k[1], k[0]) not in s_]); u, v = Q[e[:, 0]] - Q[i], Q[e[:, 1]] - Q[i]; z = u[:, 0] * v[:, 1] - u[:, 1] * v[:, 0]
            if (z > 0).all(): break
            x = {tuple(k[::-1]) for k in e[z <= 0].tolist()}; g = np.array([bool({(f[0], f[1]), (f[1], f[2]), (f[2], f[0])} & x) for f in T.tolist()]) & ~m      # le creux n'est pas vu du point : y ajouter le triangle d'en face
            if not g.any(): break
            m = m | g
        T = np.r_[T[~m], np.c_[e, np.full(len(e), i)]]
    return T[(T < n).all(1)]


def _impose(T, P, E):
    """retablit les aretes E par echanges de diagonale (Sloan)"""
    or_ = lambda a, b, c: (P[b, 0] - P[a, 0]) * (P[c, 1] - P[a, 1]) - (P[b, 1] - P[a, 1]) * (P[c, 0] - P[a, 0]); T = [list(t) for t in T.tolist()]; A = {}
    for i, t in enumerate(T):
        for k in range(3): A[(t[k], t[(k + 1) % 3])] = i
    for a, b in E:
        a, b = int(a), int(b)
        if (a, b) in A or (b, a) in A: continue
        F = [(u, v) for (u, v) in A if u < v or (v, u) not in A]; F = [(u, v) for u, v in F if len({u, v, a, b}) == 4 and or_(a, b, u) * or_(a, b, v) < 0 and or_(u, v, a) * or_(u, v, b) < 0]; k = 0
        while F:
            k += 1
            if k > 4000: raise ValueError("arete impossible a retablir : bords trop proches, reduire maille_mm ou le bord roule")
            u, v = F.pop(0)
            if (u, v) not in A or (v, u) not in A: continue
            i, j = A[(u, v)], A[(v, u)]; c = [x for x in T[i] if x not in (u, v)][0]; d = [x for x in T[j] if x not in (u, v)][0]
            if not (or_(c, d, u) * or_(c, d, v) < 0 and or_(u, v, c) * or_(u, v, d) < 0): F.append((u, v)); continue
            for t in (T[i], T[j]):
                for q in range(3): A.pop((t[q], t[(q + 1) % 3]), None)
            T[i], T[j] = [c, u, d], [d, v, c]
            for w in (i, j):
                if or_(*T[w]) < 0: T[w] = T[w][::-1]
                for q in range(3): A[(T[w][q], T[w][(q + 1) % 3])] = w
            if {c, d} != {a, b} and or_(a, b, c) * or_(a, b, d) < 0 and len({a, b, c, d}) == 4: F.append((c, d))
    return np.array(T)


def _en_quads(T, P):
    """triangles reunis deux a deux, les meilleurs d'abord"""
    A = {}; o = []
    for i, t in enumerate(T.tolist()):
        for k in range(3): A[(t[k], t[(k + 1) % 3])] = (i, t[(k + 2) % 3])
    for (u, v), (i, c) in A.items():
        if (v, u) in A and u < v:
            j, d = A[(v, u)]; q = [c, u, d, v]; X = P[q]; e = np.roll(X, -1, 0) - X; l = np.linalg.norm(e, axis=1) + 1e-12; f = np.roll(e, -1, 0); g = np.roll(l, -1); s = (e[:, 0] * f[:, 1] - e[:, 1] * f[:, 0]) / (l * g)
            if s.min() > .45: o.append((-s.min(), i, j, q))
    pris = set(); R = []
    for _, i, j, q in sorted(o):
        if i in pris or j in pris: continue
        pris |= {i, j}; R.append(q)
    return np.array(R + [list(t) + [-1] for i, t in enumerate(T.tolist()) if i not in pris], int).reshape(-1, 4)


def remplit(bords, maille_mm=(22.0, 40.0)):
    """points de carte et faces entre des boucles de stations ([ext, trou, trou...], chacune (n, 2), sens direct) ; les points des boucles viennent d'abord, dans l'ordre, sans etre changes. La grille est la meme pour tous (multiples du pas)."""
    pas = np.array(maille_mm, float) / IN; n = [len(b) for b in bords]; d = np.r_[0, np.cumsum(n)]; B = np.concatenate(bords); Z = B / pas; bz = [b / pas for b in bords]; lo, hi = np.floor(Z[: n[0]].min(0)).astype(int), np.ceil(Z[: n[0]].max(0)).astype(int); I, J = np.meshgrid(np.arange(lo[0], hi[0] + 1), np.arange(lo[1], hi[1] + 1), indexing="ij"); G = np.stack([I, J], -1).reshape(-1, 2).astype(float); shp = I.shape
    seg = [(b, np.roll(b, -1, 0)) for b in bz]; a0, a1 = np.concatenate([s[0] for s in seg]), np.concatenate([s[1] for s in seg])
    def loin(X):
        u = a1 - a0; w = (u * u).sum(1) + 1e-15; m = np.zeros(len(X))
        for k in range(0, len(X), 1500): r = X[k:k + 1500, None] - a0[None]; t = np.clip((r * u).sum(2) / w, 0, 1); m[k:k + 1500] = np.linalg.norm(r - t[..., None] * u, axis=2).min(1)
        return m
    ok = dans(G, bz[0])
    for b in bz[1:]: ok &= ~dans(G, b)
    ok &= np.where(ok, loin(G), 0) > .45; ok = ok.reshape(shp); c = ok[:-1, :-1] & ok[1:, :-1] & ok[:-1, 1:] & ok[1:, 1:]; ci, cj = np.nonzero(c)
    if len(ci): m = loin(np.r_[np.c_[I[ci, cj] + .5, J[ci, cj]], np.c_[I[ci, cj] + .5, J[ci, cj] + 1], np.c_[I[ci, cj], J[ci, cj] + .5], np.c_[I[ci, cj] + 1, J[ci, cj] + .5]]).reshape(4, -1).min(0) > .5; c[ci[~m], cj[~m]] = False
    num = -np.ones(shp, int); u = np.zeros(shp, bool); u[:-1, :-1] |= c; u[1:, :-1] |= c; u[:-1, 1:] |= c; u[1:, 1:] |= c; num[u] = len(B) + np.arange(u.sum()); Pg = np.stack([I[u], J[u]], 1).astype(float); ci, cj = np.nonzero(c); Q = np.stack([num[ci, cj], num[ci + 1, cj], num[ci + 1, cj + 1], num[ci, cj + 1]], 1); X = np.r_[Z, Pg]
    E = np.concatenate([Q[:, [k, (k + 1) % 4]] for k in range(4)]) if len(Q) else np.zeros((0, 2), int); s = set(map(tuple, E.tolist())); R = [e for e in s if (e[1], e[0]) not in s]; w = sorted({i for e in R for i in e}); idx = np.r_[np.arange(len(B)), np.array(w, int)].astype(int); inv = {int(k): i for i, k in enumerate(idx)}; Y = X[idx] + np.random.default_rng(3).normal(0, 1e-7, (len(idx), 2))
    T = _delaunay(Y); Eb = [(d[k] + i, d[k] + (i + 1) % n[k]) for k in range(len(n)) for i in range(n[k])] + [(inv[a], inv[b]) for a, b in R]; T = _impose(T, Y, Eb)
    ded = {(a, b) if k < n[0] else (b, a) for k, (a, b) in enumerate(Eb[: len(B)])} | {(b, a) for a, b in Eb[len(B):]}; deh = {(b, a) for a, b in ded}; A = {}      # dedans ou dehors : de proche en proche depuis les aretes de bord, sans les traverser
    for i, f in enumerate(T.tolist()):
        for k in range(3): A[(f[k], f[(k + 1) % 3])] = i
    etat = {A[e]: v for S_, v in ((ded, True), (deh, False)) for e in S_ if e in A}; pile = list(etat)
    while pile:
        i = pile.pop(); f = T[i].tolist()
        for k in range(3):
            e = (f[k], f[(k + 1) % 3]); o = (e[1], e[0])
            if e in ded or e in deh or o not in A or A[o] in etat: continue
            etat[A[o]] = etat[i]; pile.append(A[o])
    m = np.array([etat.get(i, False) for i in range(len(T))])
    T = T[m]; ar = lambda q: .5 * (q[:, 0] * np.roll(q[:, 1], -1) - np.roll(q[:, 0], -1) * q[:, 1]).sum(); t = X[idx][T]; a = .5 * ((t[:, 1, 0] - t[:, 0, 0]) * (t[:, 2, 1] - t[:, 0, 1]) - (t[:, 1, 1] - t[:, 0, 1]) * (t[:, 2, 0] - t[:, 0, 0])); voulu = ar(bz[0]) - sum(ar(b) for b in bz[1:]) - len(Q)
    if abs(a.sum() - voulu) > 1e-3 * abs(ar(bz[0])) + 1e-4 or a.min() < -1e-6: raise ValueError("remplissage incomplet (aire %.4f au lieu de %.4f) : les bords se touchent ou se croisent" % (a.sum(), voulu))
    F = _en_quads(T, X[idx]); F = np.where(F >= 0, idx[F], -1); return X * pas, np.r_[np.c_[Q], F].astype(int)


# ------------------------------------------------------------------ panneaux
def _rangs(bord_mm, retombee_mm, garde_mm, n_arc):
    """profil du bord, de l'interieur vers le chant : (recul t, hauteur e, sinus de la normale vers le dehors, chemin deroule)"""
    r = bord_mm; R = [(r + garde_mm, 0., 0., 0.)] if garde_mm > 0 else []; n = n_arc or max(3, int(math.ceil(90 / 22.)), int(math.ceil(math.pi / 2 / (2 * math.acos(max(0., 1 - .03 / max(r, .03)))))))
    if r > 0:
        for k in range(n + 1): w = math.pi / 2 * k / n; R.append((r - r * math.sin(w), -(r - r * math.cos(w)), math.sin(w), garde_mm + r * w))
    else: R.append((0., 0., 0., garde_mm))
    ch = []
    if retombee_mm > r + 1e-6: ch = [(0., -r, 1., R[-1][3]), (0., -retombee_mm, 1., R[-1][3] + retombee_mm - r)]
    return R, ch


def _boucle(c, dehors, pas_mm, R, ch, relief, q0, e_mm, l=None):
    """rangs d'un bord ferme. dehors = +1 : la matiere est dans la boucle ; -1 : la boucle est un trou"""
    l = c.stations(pas_mm) if l is None else l; q, n = c.a(l), c.normale(l) * dehors; k = len(l); V, N, U, F, T = [], [], [], [], []; tmax = R[0][0]; L0 = uv(q - n * (tmax / IN), q0); du = _unit(uv(q + n * .02, q0) - uv(q - n * .02, q0))
    for t, e, sn, ch_ in R + ch:
        Q = q - n * (t / IN); P, M = _pose(Q, e + e_mm, relief)
        if sn > 0: W = _ev(_CS, Q, 1, 0) * n[:, :1] + _ev(_CS, Q, 0, 1) * n[:, 1:]; W = _unit(W - (W * M).sum(1)[:, None] * M); M = _unit(M * math.sqrt(max(0., 1 - sn * sn)) + W * sn)
        V.append(P); N.append(M); U.append(L0 + du * ch_)
    m = len(R); j = np.arange(k); s = (j + 1) % k
    for i in list(range(m - 1)) + ([m] if ch else []):                                 # la couture (dernier -> premier point) est coupee dans les UV : rien, le contour est ferme et les UV viennent du developpement
        a, b = i * k, (i + 1) * k; f = np.stack([a + j, b + j, b + s, a + s], 1); F.append(f if dehors > 0 else f[:, ::-1]); T += ["chant" if i >= m else "bord"] * k
    return q - n * (tmax / IN), np.concatenate(V), np.concatenate(N), np.concatenate(U), (np.concatenate(F) if F else np.zeros((0, 4), int)), T


def panneau(ext, trous=(), bord_mm=2.0, retombee_mm=6.0, garde_mm=1.5, pas_mm=14.0, maille_mm=(22.0, 40.0), relief=None, e_mm=0.0, bord_trous_mm=None, retombee_trous_mm=None, n_arc=0, tendre=True):
    """panneau de S limite par la boucle ext, perce des boucles trous (Courbes fermees, deja reculees du jeu : bord() ou contour()).
    bord_mm : rayon du bord roule (0 : arete vive) ; retombee_mm : profondeur du chant sous la face (0 : pas de chant) ; bord_trous_mm, retombee_trous_mm : les memes pour les trous ; garde_mm : rang plat qui suit le bord ;
    pas_mm : pas des points le long des bords ; maille_mm : pas de la grille (suivant s, suivant a) ; tendre : UV a densite constante.
    Un arrondi du contour doit depasser bord_mm + garde_mm (coins_mm de contour() >= 4 avec les valeurs d'office)."""
    ext = C(ext); trous = [C(t) for t in trous]; q0 = ext.q.mean(0); D = []; bt = bord_mm if bord_trous_mm is None else bord_trous_mm; rt = retombee_mm if retombee_trous_mm is None else retombee_trous_mm
    for c, s, r, h in [(ext, 1, bord_mm, retombee_mm)] + [(t, -1, bt, rt) for t in trous]: R, ch = _rangs(r, h, garde_mm, n_arc); D.append(_boucle(c, s, pas_mm, R, ch, relief, q0, e_mm))
    for d, c in zip(D, [ext] + trous):
        z = np.roll(d[0], -1, 0) - d[0]; w = c.tangente(c.stations(pas_mm));
        if ((z * w).sum(1) <= 0).any(): raise ValueError("%s : un arrondi du contour est plus serre que le bord roule (%.1f mm) ; augmenter coins_mm ou reduire bord_mm" % (c.nom, bord_mm + garde_mm))
    X, F = remplit([d[0] for d in D], maille_mm); nb = [len(d[0]) for d in D]; ni = sum(nb); P, N = _pose(X[ni:], e_mm, relief); V, M, U, Fa, T = [P], [N], [uv(X[ni:], q0)], [], []; dec = [len(P)]
    for d in D: V.append(d[1]); M.append(d[2]); U.append(d[3]); Fa.append(d[4] + dec[-1]); T += d[5]; dec.append(dec[-1] + len(d[1]))
    corr = np.concatenate([dec[i] + np.arange(nb[i]) for i in range(len(D))] + [np.arange(len(P))]); G = np.where(F >= 0, corr[F], -1); m = Maille(np.concatenate(V), np.concatenate(M), np.r_[G, np.concatenate(Fa)], np.concatenate(U), ["face"] * len(G) + T); return detend(m) if tendre else m


def anneau(ext, trou, rangs=4, bord_mm=2.0, retombee_mm=6.0, garde_mm=1.5, pas_mm=14.0, relief=None, e_mm=0.0, serre=1.0, tendre=True):
    """bande entre deux boucles, tout en quadrilateres : meme nombre de points des deux cotes, rangs intermediaires qui passent d'un bord a l'autre. Pour un tour de vitre ou de hublot ; les deux boucles doivent se ressembler."""
    ext, trou = C(ext), C(trou); q0 = ext.q.mean(0); l = ext.stations(pas_mm); lt = trou.stations(pas_mm); n = max(len(l), len(lt)); l = np.interp(np.arange(n) * len(l) / n, np.arange(len(l) + 1), np.r_[l, ext.longueur_mm]); L = trou.longueur_mm; k = trou.proche(ext.a(l))[0]; k = np.unwrap(k * 2 * np.pi / L) * L / 2 / np.pi; k = np.maximum.accumulate(k)
    x = l / ext.longueur_mm; v = k - x * L; w = max(3, n // 24); g = np.ones(2 * w + 1) / (2 * w + 1)
    for _ in range(3): v = np.convolve(np.r_[v[-w:], v, v[:w]], g, "valid")
    k = v + x * L; assert (np.diff(k) > 0).all() and k[0] + L > k[-1], "anneau : boucles trop differentes, prendre panneau()"
    R, ch = _rangs(bord_mm, retombee_mm, garde_mm, 0); A, B = _boucle(ext, 1, pas_mm, R, ch, relief, q0, e_mm, l), _boucle(trou, -1, pas_mm, R, ch, relief, q0, e_mm, k); V, M, U, F, T = [A[1], B[1]], [A[2], B[2]], [A[3], B[3]], [A[4], B[4] + len(A[1])], A[5] + B[5]; na, nv = len(A[1]), len(A[1]) + len(B[1]); pr = np.arange(n)
    for i in range(1, rangs + 1):
        if i < rangs: t = (i / rangs) ** serre; q = A[0] * (1 - t) + B[0] * t; P, N = _pose(q, e_mm, relief); V.append(P); M.append(N); U.append(uv(q, q0)); su = nv + (i - 1) * n + np.arange(n)
        else: su = na + np.arange(n)
        s = np.roll(np.arange(n), -1); F.append(np.stack([pr, pr[s], su[s], su], 1)); T += ["face"] * n; pr = su
    m = Maille(np.concatenate(V), np.concatenate(M), np.concatenate(F), np.concatenate(U), T); return detend(m) if tendre else m


def balayage(courbe, profil, pas_mm=14.0, vive=35.0, boucle_profil=False, etiquette="balayage", retourne=False, l=None, bouts=False):
    """profil [(t, e)...] en mm : t vers le dehors de la courbe (a droite pour une courbe ouverte), e vers la cabine. Donner le profil dans le sens des t croissants pour une face vue de la cabine. Aretes du profil plus vives que `vive` degres : normales separees.
    UV : u le long de la courbe, v le long du profil."""
    c = C(courbe); l = c.stations(pas_mm) if l is None else np.asarray(l, float); q, n = c.a(l), c.normale(l); p = np.asarray(profil, float); p = np.r_[p, p[:1]] if boucle_profil else p; d = np.diff(p, axis=0); g = np.linalg.norm(d, axis=1) > 1e-9; p = p[np.r_[True, g]]; d = d[g]; lo = np.linalg.norm(d, axis=1); d = d / lo[:, None]; ns = np.stack([-d[:, 1], d[:, 0]], 1); m = len(ns); h = np.r_[0, np.cumsum(lo)]
    rangs = []                                                                       # (point du profil, normale dans le plan du profil, v)
    seg = []
    for i in range(m):
        def nm(j, bout):
            k = j - 1 if bout == 0 else j + 1
            if boucle_profil: k %= m
            if 0 <= k < m and ns[k] @ ns[j] > math.cos(math.radians(vive)): return _unit(ns[k] * lo[j] + ns[j] * lo[k])
            return ns[j]
        a, b = nm(i, 0), nm(i, 1)
        if rangs and np.allclose(rangs[-1][1], a, atol=1e-9) and np.allclose(rangs[-1][0], p[i]): ia = len(rangs) - 1
        else: rangs.append((p[i], a, h[i])); ia = len(rangs) - 1
        rangs.append((p[i + 1], b, h[i + 1])); seg.append((ia, len(rangs) - 1))
    if c.ferme: l = np.r_[l, c.longueur_mm]; q, n = np.r_[q, q[:1]], np.r_[n, n[:1]]
    k = len(l); V, N, U = [], [], []
    for (t, e), (nt, ne), v in rangs:
        Q = q + n * (t / IN); P, M = point(Q, e), normale(Q); W = _ev(_CS, Q, 1, 0) * n[:, :1] + _ev(_CS, Q, 0, 1) * n[:, 1:]; W = _unit(W - (W * M).sum(1)[:, None] * M); V.append(P); N.append(_unit(W * nt + M * ne)); U.append(np.stack([l, np.full(k, v)], 1))
    j = np.arange(k - 1); F = np.concatenate([np.stack([a * k + j, a * k + j + 1, b * k + j + 1, b * k + j], 1)[:, ::-1] for a, b in seg]); m_ = Maille(np.concatenate(V), np.concatenate(N), F, np.concatenate(U), etiquette); f = m_.F[len(m_.F) // 2]; g = np.cross(m_.V[f[1]] - m_.V[f[0]], m_.V[f[2]] - m_.V[f[0]])
    if g @ m_.N[f].sum(0) < 0: m_.F = m_.F[:, ::-1].copy()
    u = m_.UV[m_.F]; a = u[:, 1] - u[:, 0]; b = u[:, 2] - u[:, 0]
    if (a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0]).sum() * (-1 if retourne else 1) < 0: m_.UV = m_.UV * [1, -1]                # jamais en miroir
    if bouts and not c.ferme: m_ = m_ + _bouchons(c, l, p, etiquette)
    return m_.retourne() if retourne else m_


def _bouchons(c, l, p, etq):
    """faces planes aux deux bouts d'un balayage ouvert (profil convexe ou presque)"""
    r = 0
    for x, s in ((l[0], -1), (l[-1], 1)):
        q, n = c.a(x), c.normale(x); P = np.concatenate([point(q + n * (t / IN), e) for t, e in p]); t_ = _unit(point(c.a(x + .5)) - point(c.a(x - .5)))[0] * s; k = len(P); F = np.array([(0, i, i + 1, -1) for i in range(1, k - 1)]); g = sum(np.cross(P[f[1]] - P[0], P[f[2]] - P[0]) for f in F) @ t_; F = F if g > 0 else F[:, [0, 2, 1, 3]]; r = r + Maille(P, np.repeat(t_[None], k, 0), F, np.asarray(p), etq)
    return r


def gorge(courbe, jeu_mm=JEU_PORTE, prof_mm=3.0, sous_mm=3.0, bombe_mm=.6, pas_mm=14.0, etiquette="joint_noir"):
    """joint noir continu au fond du jeu : large de jeu + 2 x sous_mm, il passe sous les deux bords ; son dos bombe affleure a prof_mm sous la face. Les deux panneaux doivent avoir retombee_mm > prof_mm."""
    w = jeu_mm / 2 + sous_mm; t = np.linspace(-1, 1, 9); return balayage(courbe, np.stack([t * w, -prof_mm - bombe_mm * t * t * (w * 2 / jeu_mm) ** 2 * .5], 1), pas_mm, etiquette=etiquette)


def ebrasement(nom, d_verre_mm=12.0, debord_mm=0.0, bord_mm=8.0, rangs=8, pas_mm=14.0, jeu_mm=0.0, etiquette="ebrasement", relief=None, tendre=True):
    """nappe lisse qui part de la courbe `nom` de S, tangente a S, et finit d'equerre a la peau au bord de la glace, a d_verre_mm sous la peau exterieure. debord_mm > 0 : elle s'arrete en dedans du contour de la glace (cache le bord du verre). bord_mm : douceur du depart (rayon approche). rangs=12 ou plus si on le voit de pres (a 8, le reflet zigzague a 10 cm).
    A poser contre panneau(..., trous=[K.C(nom)], bord_trous_mm=0, retombee_trous_mm=0) : memes points si pas_mm est le meme."""
    c = C(nom).decale(jeu_mm / 2) if jeu_mm else C(nom); v = verre(nom); l = c.stations(pas_mm); q, n = c.a(l), c.normale(l); k = v.proche(q)[0]; L = v.longueur_mm; k = np.unwrap(k * 2 * np.pi / L) * L / 2 / np.pi; x = l / c.longueur_mm; r = k - x * L; w = max(2, len(l) // 24); g = np.ones(2 * w + 1) / (2 * w + 1); r = np.convolve(np.r_[r[-w:], r, r[:w]], g, "valid"); k = r + x * L
    qv = v.a(k) - v.normale(k) * (debord_mm / IN); P0, M = _pose(q, 0.0, relief); W = -(_ev(_CS, q, 1, 0) * n[:, :1] + _ev(_CS, q, 0, 1) * n[:, 1:]); W = _unit(W - (W * M).sum(1)[:, None] * M); P1 = exterieur(qv, d_verre_mm); X = -normale(qv, _CX); dist = np.linalg.norm(P1 - P0, axis=1); h0 = np.minimum(bord_mm * 3 / IN, 1.6 * dist)[:, None]; h1 = (.9 * dist)[:, None]
    t = np.r_[0, np.linspace(0, 1, rangs + 1)[1:]] ** 1.25; H = lambda u: ((1 + 2 * u) * (1 - u) ** 2 * P0 + u * (1 - u) ** 2 * h0 * W + u * u * (3 - 2 * u) * P1 + u * u * (u - 1) * h1 * X); dH = lambda u: ((6 * u * u - 6 * u) * P0 + (3 * u * u - 4 * u + 1) * h0 * W + (6 * u - 6 * u * u) * P1 + (3 * u * u - 2 * u) * h1 * X)
    m = len(l); G = np.stack([H(u) for u in t]); D = np.stack([dH(max(u, 1e-3)) for u in t]); Tg = np.roll(G, -1, 1) - np.roll(G, 1, 1); N = _unit(np.cross(D, Tg)); N *= np.sign((N[0] * M).sum(1))[None, :, None]; N[0] = M; lv = np.r_[np.zeros((1, m)), np.cumsum(np.linalg.norm(np.diff(G, axis=0), axis=2), 0)] * IN; V = np.concatenate([G, G[:, :1]], 1); N = np.concatenate([N, N[:, :1]], 1); U = np.stack([np.broadcast_to(np.r_[l, c.longueur_mm], (len(t), m + 1)), np.concatenate([lv, lv[:, :1]], 1)], -1); i, j = np.meshgrid(np.arange(len(t) - 1), np.arange(m), indexing="ij"); a = (i * (m + 1) + j).ravel(); F = np.stack([a, a + 1, a + m + 2, a + m + 1], 1)
    f = F[0]; X_ = V.reshape(-1, 3); g = np.cross(X_[f[1]] - X_[f[0]], X_[f[2]] - X_[f[0]]) @ N.reshape(-1, 3)[f[0]]; m_ = Maille(X_, N.reshape(-1, 3), F if g > 0 else F[:, ::-1], U.reshape(-1, 2), etiquette); return detend(m_) if tendre else m_


# ================================================================== controles
AXES = {"PORTE_PILOTE": ((25.30, -4.10, -114.40), (25.60, 7.80, -113.20), -119.0, "porte_pilote"), "PORTE_CABINE": ((12.71, 33.19, -196.0), (12.67, 31.18, -240.0), -102.5, "porte_cabine")}      # copie de cotes_fuselage.AXES


def ouvre(P, t, ouvrant="PORTE_PILOTE"):
    A, B, w, _ = AXES[ouvrant]; A = np.array(A); u = _unit(np.array(B) - A); x = math.radians(w * t); X = np.array([[0, -u[2], u[1]], [u[2], 0, -u[0]], [-u[1], u[0], 0]]); R = np.eye(3) + math.sin(x) * X + (1 - math.cos(x)) * X @ X; return (np.asarray(P, float) - A) @ R.T + A


def degagement(V, ouvrant="PORTE_PILOTE", d_tole_mm=2.0, droit_mm=12.0, detail=False):
    """plus petite distance (mm, dans la carte) entre les points V de l'ouvrant et la paroi droite de la baie pendant l'ouverture. Negatif : ca touche. Paroi supposee : d'equerre a S sur droit_mm, puis droite jusqu'au trou de la tole (contour exterieur, a d_tole_mm sous la peau) ; c'est aussi la forme conseillee pour la baie. Se sert de tous les points donnes : passer m.V d'une maille, chant compris."""
    V = np.atleast_2d(np.asarray(V, float)); n = AXES[ouvrant][3]; c, v = C(n), verre(n); R = np.full(len(V), np.inf); Tm = np.zeros(len(V)); ang = np.r_[0, .002, .004, .006, .009, .012, .016, .02, .025, .03, .036, .043, .05, .06, .07, .08, .095, .11, .13, .16, .2, .26, .34, .45]
    for t in ang:
        q, d = vers_carte(ouvre(V, t, ouvrant), "X"); D = epaisseur(q); g = (d > -1.0) & (d < D + 1) & (np.abs(q[:, 0]) < 74);
        if not g.any(): continue
        x = np.clip((d[g] - d_tole_mm) / (D[g] - droit_mm - d_tole_mm), 0, 1); e0, e1 = v.proche(q[g])[1], c.proche(vers_carte(ouvre(V, t, ouvrant)[g])[0])[1]; e = -(e0 * (1 - x) + e1 * x); i = np.flatnonzero(g); m = e < R[i]; R[i[m]] = e[m]; Tm[i[m]] = t
    return (R, Tm) if detail else float(R[np.isfinite(R)].min())


def _coupe(m, O, T, W, N, w_mm):
    """coupe de la maille par le plan (O, T), en mm : segments ((t, e), (t, e)) a moins de w_mm"""
    t = m._tri; P = m._P; g = (np.abs((m._c - O) @ T) < m._r) & (np.linalg.norm(m._c - O, axis=1) < m._r + w_mm / IN * 1.5); X = P[g] - O; h = X @ T; r = []
    a, b = X[:, [0, 1, 2]], X[:, [1, 2, 0]]; ha, hb = h[:, [0, 1, 2]], h[:, [1, 2, 0]]; k = (ha > 0) != (hb > 0); u = np.where(k, ha / np.where(ha == hb, 1, ha - hb), 0)[..., None]; I = a + (b - a) * u; o = k.sum(1) == 2
    if not o.any(): return np.zeros((0, 2, 2))
    I = I[o][k[o]].reshape(-1, 2, 3) * IN; return np.stack([I @ W, I @ N], -1)


def controle_joint(A, B, courbe, pas_mm=10.0, prof_mm=2.5, w_mm=25.0):
    """tous les pas_mm le long de la courbe : jeu (mm) entre A (cote dedans / gauche du parcours) et B, compte entre les deux bords jusqu'a prof_mm sous la face ; marche (mm) = hauteur de B moins hauteur de A, a 6 mm de l'axe. nan = pas de matiere trouvee."""
    c = C(courbe); l = np.arange(0, c.longueur_mm, pas_mm); q, n = c.a(l), c.normale(l); N = normale(q); W = _unit(_ev(_CS, q, 1, 0) * n[:, :1] + _ev(_CS, q, 0, 1) * n[:, 1:]); T = np.cross(N, W); O = point(q); J, M = np.full(len(l), np.nan), np.full(len(l), np.nan)
    for m in (A, B): t = m.triangles(); m._tri = t; m._P = m.V[t]; m._c = m._P.mean(1); m._r = np.linalg.norm(m._P - m._c[:, None], axis=2).max(1)
    def cote(S, s):
        Z = S * [s, 1]; Z = Z[(Z[:, :, 1].max(1) > -prof_mm) & (Z[:, :, 0].min(1) < w_mm) & (Z[:, :, 0].max(1) > -3)]
        if not len(Z): return np.nan, np.nan
        k = np.linspace(0, 1, 9)[None, :, None]; Y = (Z[:, :1] * (1 - k) + Z[:, 1:] * k).reshape(-1, 2); Y = Y[Y[:, 1] > -prof_mm]; x = Z[(Z[:, :, 0].min(1) <= 6) & (Z[:, :, 0].max(1) >= 6)]; h = np.nan
        if len(x): d = x[:, 1, 0] - x[:, 0, 0]; f = np.where(np.abs(d) > 1e-9, (6 - x[:, 0, 0]) / np.where(np.abs(d) > 1e-9, d, 1), 0); h = float((x[:, 0, 1] + f * (x[:, 1, 1] - x[:, 0, 1])).max())
        return (float(Y[:, 0].min()) if len(Y) else np.nan), h
    for i in range(len(l)): a, ha = cote(_coupe(A, O[i], T[i], W[i], N[i], w_mm), -1); b, hb = cote(_coupe(B, O[i], T[i], W[i], N[i], w_mm), 1); J[i], M[i] = a + b, hb - ha
    return dict(l=l, q=q, jeu=J, marche=M)


# ================================================================== exemple
def exemple():
    """porte pilote et son entourage, joint compris : la facon attendue de se servir du fichier"""
    porte = panneau(bord("porte_pilote", "dedans"), [C("vitre_porte")], bord_mm=2.5, retombee_mm=10, bord_trous_mm=0, retombee_trous_mm=0) + ebrasement("vitre_porte", 12)
    autour = anneau(C("porte_pilote").decale(60), bord("porte_pilote", "dehors"), rangs=3, bord_mm=2.5, retombee_mm=10); joint = gorge("porte_pilote"); return porte, autour, joint


if __name__ == "__main__":
    import time
    t = time.time(); p, a, j = exemple(); r = controle_joint(p, a, "porte_pilote"); print("porte %d triangles, entourage %d, joint %d (%.1f s)" % (p.nb, a.nb, j.nb, time.time() - t)); print("jeu %.2f a %.2f mm ; marche au plus %.3f mm ; %d mesures, %d sans matiere" % (np.nanmin(r["jeu"]), np.nanmax(r["jeu"]), np.nanmax(np.abs(r["marche"])), len(r["l"]), int(np.isnan(r["jeu"]).sum())))
    print("densite UV (min, max, 2 %%, 98 %%) : %.3f %.3f %.3f %.3f" % densite(p.garde("face", "bord")))
