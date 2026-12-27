# -*- coding: utf-8 -*-
"""Bout de l'aile gauche du TBM 960, module « saumon » : winglet, piece peinte du bord d'attaque, glace des feux et son cadre, compartiment noir, bloc phare et roulage (Whelen 71674),
bloc navigation, eclats et reconnaissance (Whelen 71170), meches d'electricite statique, nervure de fermeture. Tout est decrit a gauche (x > 0), au repos ; groupe AILE (fixe).

Peau : surface commune PEAU, sauf le bord d'attaque (tableau NEZ, places 232 au sommet) et le bord de fuite (tableau ARR, places 246 au sommet), recales sur des photos ; l'ecart s'annule avant la limite avec le module peau. La silhouette de face est celle de la surface commune, sauf le dessous du coude (tableau COUDE) : descendu de 6 a 8 mm pour rejoindre la silhouette mesuree. Si surface_aile.py recoit un jour ces corrections, vider ces trois tableaux.
Places (q, v) : q = position en envergure (= x sur l'aile), v = longueur le long de la section depuis le bord d'attaque, negative dessus / dedans, positive dessous / dehors."""
import math
import numpy as np
import cotes_aile as G
import surface_aile as S
import rubans as RB
import tolerie as T
from geo import Piece, somme, revolution, extrusion, boite, cercle, courbe, rot, tra, tessellate_polygon, Vector
from formes import repere, bloc, rect, adouci, rentre, balaye, propre, norme
from cotes_aile import mm

MM = 1 / 25.4
QS = float(S.Q_SOMMET)
LIM = np.asarray(G.LIMITE_SAUMON, float)

# ================================================================== 1. SURFACE : peau commune et bord d'attaque corrige
# Le rendu officiel de dessus du TBM 960 (5,7 px/in, camera calee a .2 px sur le bord d'attaque de l'aile et a .5 px sur le haut du winglet communs) et la photo aerienne de F-HAHF donnent le meme contour :
# le bord d'attaque reste DROIT jusqu'a x 239,5 puis tourne court vers le winglet. La surface commune coupe ce coin (jusqu'a 6,9 in trop en arriere a q 244 : sa table prend la crete de l'extrados vue de cote
# pour le bord d'attaque). Ecart ferme par ce tableau : .9 px (4 mm) sur le rendu, .6 px (3 mm) sur la photo. Vue de face et limite avec la peau inchangees.
NEZ = np.array([(232.5, 0), (234, .12), (236, .85), (237.5, 2.1), (239, 3.92), (240, 4.95), (241, 5.85), (242, 6.48), (243, 6.85), (244, 6.9), (245, 6.55), (246, 5.5), (247.5, 3.3), (249, 2.05), (250.2, 1.15), (251.5, .52), (252.5, .40), (253.5, .41), (254.5, .47), (255.5, .44), (256.5, .33), (257.5, .22), (258.5, .08), (259.5, -.08), (260.5, -.23), (261.5, -.34), (262.5, -.44), (263.5, -.55), (264.5, -.66), (265.5, -.76), (268, -.95)])      # q, avance vers le nez (in) [M]
# Du coude au sommet : F-HAHF (camera calee, 15 px/in) et F-HEGM (winglet droit retourne, 55 mm, 100 px/in) donnent la meme correction a .1 in pres : bord d'attaque .5 in plus en avant a q 255, .76 plus en arriere au sommet ; bord de fuite .3 in plus en avant vers q 254.
ARR = np.array([(246, 0), (248, .08), (249.5, .18), (250.5, .27), (252, .32), (254, .35), (255.5, .35), (257, .30), (258.5, .22), (260, .17), (262, .10), (264, .03), (265.5, -.05), (268, -.08)])      # q, avance du bord de fuite (in) [M]


def _doux(t, a=0.0, b=1.0): u = np.clip((np.asarray(t, float) - a) / (b - a), 0, 1); return u ** 3 * (10 - 15 * u + 6 * u * u)      # passage de 0 a 1 a courbure continue


def _souple(x, y, pas, fidele=True):
    """courbe a courbure continue (B-spline cubique, un noeud tous les `pas` pouces) au plus pres d'une table de mesures : reliee par morceaux, la table cassait le reflet a chaque ligne"""
    q0 = x[0] - 4 * pas; n = int(math.ceil((x[-1] - x[0]) / pas)) + 9; f = S.pchip(x, y); g = q0 + pas * np.arange(n); c = f(np.clip(g, x[0], x[-1]))
    if fidele: c = c - np.r_[0, np.diff(c, 2), 0] / 6
    def b(q): u = np.clip((np.asarray(q, float) - q0) / pas, 1, n - 3 - 1e-9); i = np.floor(u).astype(int); t = u - i; return ((1 - t) ** 3 * c[i - 1] + (3 * t ** 3 - 6 * t * t + 4) * c[i] + (-3 * t ** 3 + 3 * t * t + 3 * t + 1) * c[i + 1] + t ** 3 * c[i + 2]) / 6
    return b


_AV = _souple(NEZ[:, 0], NEZ[:, 1], 1.1); _BA0 = S.BA; _AR = _souple(ARR[:, 0], ARR[:, 1], 1.6); _BF0 = S.BF


# Dessous du coude : le ventre et le bord de fuite descendent un peu plus que la surface commune, de 6 a 7 mm sur la silhouette de face mesuree (SILHOUETTE_EXT) et de .3 a .6 in sur F-HEGM et F-HAHF.
# Depart nul a la limite avec l'aileron et la peau (240) : la correction est donc partielle vers 240-242.
# mesures [M] : 241 .08, 242 .22, 243 .32, 244 .34, 245 .27, 246 .18, 247 .10, 248,5 .03. Suivies au point pres, elles creusaient puis bombaient le dessous sur deux pouces : une ride dans le reflet, sur toute la corde.
# Courbe retenue : la plus proche des mesures (2,7 mm au plus) dont la courbure totale, chemin compris, ne change presque plus de signe (outils de la refonte : refonte/ailes/travail/coude.py)
COUDE = np.array([(240, 0), (240.5, .0073), (241, .0299), (241.5, .0680), (242, .1166), (242.5, .1682), (243, .2153), (243.5, .2516), (244, .2730), (244.5, .2782), (245, .2679), (245.5, .2446), (246, .2121), (246.5, .1746), (247, .1359), (247.5, .0996), (248, .0679), (248.5, .0424), (249, .0235), (249.5, .0110), (250, .0039), (250.5, .0007), (251, 0)])      # q, descente (in) du bord de fuite, perpendiculaire au chemin vu de face ; partage dans la section [E]
_CO = _souple(COUDE[:, 0], COUDE[:, 1], .5)
def _coude(q): q = np.asarray(q, float); return np.where((q > COUDE[0, 0]) & (q < COUDE[-1, 0]), _CO(q), 0.0)      # part de zero sans pli : la peau et l'aileron s'arretent la


# Bord d'attaque total : la somme de deux tables mesurees ondulait de 1,4 mm entre q 233 et 239, assez pour briser les rayures de reflet au-dessus de la baie des feux. Il suit maintenant la droite de l'aile jusqu'a 237, puis la quitte
# en cube (q - 237)^3, a 1,6 mm au plus des memes mesures, et rejoint la table a partir de 242.
def _quitte(q): q = np.asarray(q, float); return S.a_ba(q) + float(_BA0(231.0) - S.a_ba(231.0)) - .0172 * np.maximum(q - 237.0, 0) ** 3
_gq = np.arange(229.0, 270.0, .25); _w = _doux(_gq, 240.2, 243.2); _BC = _souple(_gq, (1 - _w) * (_quitte(_gq) - _BA0(_gq)) + _w * _AV(_gq), .9)
def _av(q): q = np.asarray(q, float); return _BC(q) * _doux(q, 231.0, 233.0)
def ba(q): return _BA0(q) + _av(q)      # bras axial du bord d'attaque corrige
def _ar(q): q = np.asarray(q, float); return _AR(q) * _doux(q, ARR[0, 0], ARR[0, 0] + 2.5)
def bf(q): return _BF0(q) + _ar(q)      # et du bord de fuite


_LQ = np.array([230.7, 231.96, 235.72, 236.98, 237.8, 238.8, 240.5, 242, 246, 250, 253, 256, 262]); _LS = np.array([6.6, 6.9, 7.5, 7.6, 7.7, 9, 12, 16, 23, 24, 27, 40, 60]); _LO = _souple(np.r_[229.0, _LQ + .4, 270.0], np.r_[6.6, _LS, 70.0], 1.5, False)      # longueur (in) derriere le bord d'attaque commun ou la correction a disparu (avant la limite avec la peau)


def brut(q, tau):
    """point de la peau du bout d'aile ; tau comme surface_aile.brut (-1 bord de fuite dessus, 0 bord d'attaque, +1 bord de fuite dessous)"""
    q, tau = np.broadcast_arrays(np.asarray(q, float), np.asarray(tau, float)); P = _plan(q, tau); d = _coude(q) * _doux(np.abs(tau), .22, 1.0)
    if np.any(d > 1e-9): an = S._k(S._AN, q); P = P + np.stack([d * np.sin(an), -d * np.cos(an), 0 * d], -1)
    return P


def _plan(q, tau):
    """surface commune, bords d'attaque et de fuite recales dans le plan de la section"""
    P0 = S.brut(q, tau)
    if not np.any(np.abs(_av(q)) + np.abs(_ar(q)) > 1e-9): return P0
    try: S.BA = ba; P1 = S.brut(q, tau); S.BA = _BA0; S.BF = bf; P2 = S.brut(q, tau)
    finally: S.BA, S.BF = _BA0, _BF0
    return P2 + (P1 - P0) * (1 - _doux((_BA0(q) - P0[..., 2]) / _LO(q), .22, 1.06))[..., None]


def normale_brute(q, tau, dq=.12, dt=.0016):
    q, tau = np.broadcast_arrays(np.asarray(q, float), np.asarray(tau, float)); t0, t1 = np.maximum(tau - dt, -1), np.minimum(tau + dt, 1); n = np.cross(brut(q, t1) - brut(q, t0), brut(q + dq, tau) - brut(q - dq, tau)); return n / np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-12)


class Carte:
    """carte a plat (u = -q, v) du bout d'aile, meme usage que G.PEAU ; prolongee par sa tangente au-dela du bord de fuite. meplat : pan coupe du bas du bord de fuite, face exterieure"""

    def __init__(self, meplat=False): self.meplat = meplat

    def _biseau(self, q, v):          # (creux, pente) du pan coupe
        w = np.interp(q, MEPLAT[:, 0], MEPLAT[:, 1]); e = S._long(q)[1] - v; m = self.meplat & (e < w) & (w > 1e-3); return np.where(m, P_MEPLAT * (1 - e / np.maximum(w, 1e-3)) * w / MEPLAT[:, 1].max(), 0.0), np.where(m, P_MEPLAT / MEPLAT[:, 1].max(), 0.0)

    def _n(self, q, t, v):
        n = normale_brute(q, t)
        if not self.meplat: return n
        p = self._biseau(q, v)[1]; d = brut(q, np.clip(t + 5e-4, -1, 1)) - brut(q, np.clip(t - 5e-4, -1, 1)); d /= np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-9); n = n + p[:, None] * d; return n / np.linalg.norm(n, axis=1, keepdims=True)

    def normale(self, P): P = np.asarray(P, float).reshape(-1, 2); q, t, _ = S.PEAU._qt(P); return self._n(q, t, P[:, 1])

    def point(self, P, d=0.0):
        P = np.asarray(P, float).reshape(-1, 2); q, t, o = S.PEAU._qt(P); X = brut(q, t); d = np.broadcast_to(np.asarray(d, float), (len(q),))
        if np.any(o != 0): e = brut(q, np.clip(t + 1e-3, -1, 1)) - brut(q, np.clip(t - 1e-3, -1, 1)); X = X + o[:, None] * e / np.maximum(np.linalg.norm(e, axis=1, keepdims=True), 1e-9)
        if self.meplat: d = d - self._biseau(q, P[:, 1])[0]
        return X + d[:, None] * normale_brute(q, t) if np.any(d != 0) else X


MEPLAT = np.array([(240.4, 0), (242, .62), (248, .66), (250.5, .5), (253, 0)]); P_MEPLAT = .055      # q, largeur (in) du pan coupe au bas du bord de fuite [M] F-HEGM : 15 a 19 mm, s'efface vers la meche basse ; creux 1,4 mm [E]
BOUT = Carte()


def pt(q, v, d=0.0):
    """points de la peau aux places (q, v) (tableaux de meme forme ou nombres), a la distance d hors de la peau"""
    q, v = np.broadcast_arrays(np.asarray(q, float), np.asarray(v, float)); return BOUT.point(np.stack([-q.ravel(), v.ravel()], 1), np.broadcast_to(np.asarray(d, float), q.shape).ravel()).reshape(q.shape + (3,))


def nm(q, v): q, v = np.broadcast_arrays(np.asarray(q, float), np.asarray(v, float)); return BOUT.normale(np.stack([-q.ravel(), v.ravel()], 1)).reshape(q.shape + (3,))
# ==== FIN DE LA SURFACE
PEINT, NOIR = "fuselage_ext", "interieur_noir"
RAD = math.pi / 180
lin = np.linspace
RV = np.array([0, .2, .42, .68, 1.0, 1.4, 1.9, 2.6, 3.5, 4.7, 6.1, 7.6])      # rangs autour du bord d'attaque


# ================================================================== 2. CONTOURS (q, v)
def v_a(q, a, face):
    """v du point de la peau situe au bras axial a dans la section q"""
    s = lin(0, 1, 701) * (-38 if face == "h" else 38); q = np.atleast_1d(np.asarray(q, float)); a = np.broadcast_to(np.asarray(a, float), q.shape); A = pt(q[:, None], s[None])[..., 2]; return np.array([np.interp(-x, -r[r.argmax():], s[r.argmax():]) for r, x in zip(A, a)])


def uvq(C): C = np.asarray(C, float).reshape(-1, 2); return np.stack([-C[:, 0], C[:, 1]], 1)
def fin_(P, n=5, ferme=False): return np.array(courbe([tuple(p) for p in P], n, ferme))
def tourv(q, v0, v1):
    """points du bord q = constante, de v0 a v1, resserres au bord d'attaque"""
    g = np.sort(np.r_[-RV[1:], RV, v0, v1]); a, b = min(v0, v1), max(v0, v1); g = g[(g > a - 1e-9) & (g < b + 1e-9)]; g = g[np.r_[True, np.diff(g) > .06]]; g[0], g[-1] = a, b; g = g if v1 > v0 else g[::-1]; return np.stack([np.full(len(g), q), g], 1)


Q_BOUDIN, Q_GLACE, Q_MARCHE = G.X_BOUDIN_FIN + .03, 234.52, 239.80      # joints : boudin / piece peinte ; piece peinte / glace [M] N2PD et F-HAHF (deux cameras ajustees ensemble) 234,1 a 234,9, rendu officiel 234,76 a 235,2 ; marche du bord arriere [M] 239,7 a 239,9
A_ARR = -138.35                                        # bord arriere de la piece peinte et de la glace, dessus [M] rendu officiel : -138,24 a -138,5
_ab = S.pchip(np.array([230.7, 235.5, 238.0, 239.2, 240.1, 240.8]), np.array([-139.0, -139.05, -139.9, -140.85, -142.2, -143.3]))
def a_bas(q): return _ab(np.clip(np.asarray(q, float), 230.7, 240.8))      # bord arriere dessous [M] rangee des vis de N2PD, .45 in derriere ; courbe sans coin entre les mesures
# joint exterieur de la glace, du coin de la marche (dessus) au coin de dessous, par le bord d'attaque [M] N2PD et F-HAHF (EB237651), deux cameras ajustees ensemble : ecart entre les deux photos .02 a .18 in de v -4 a v 6 ; dessus en arriere : rendu officiel
# joint exterieur de la glace, du coin de la marche (dessus) au coin de dessous, par le bord d'attaque [M] N2PD et F-HAHF (EB237651), deux cameras ajustees ensemble : ecart entre les deux photos .02 a .18 in de v -4 a v 6 ; dessus en arriere : rendu officiel. Les quatre premieres places arrondissent le coin arriere
_JO = [(239.84, -7.10), (239.89, -7.60), (240.05, -7.90), (240.35, -8.02), (240.75, -7.90), (241.3, -7.65), (242.5, -6.9), (243.7, -5.65), (244.47, -4.5), (245.02, -3.5), (245.5, -2.45), (245.75, -1.75), (245.9, -1.15), (245.99, -.55), (245.98, -.15), (245.87, .2), (245.72, .6), (245.48, 1.2), (245.23, 1.8), (244.9, 2.5), (244.37, 3.5), (243.73, 4.5), (242.99, 5.5), (242.45, 6.1), (241.8, 6.65), (241.25, 7.0)]
JO = fin_(_JO, 3)
_qh, _qb = np.r_[lin(Q_GLACE, Q_MARCHE, 7)], np.r_[lin(Q_GLACE, 240.7, 15)]
_v_marche = float(v_a(Q_MARCHE, A_ARR, "h")[0])
# contour de la glace et de son cadre : bord arriere dessus (vers le bout), marche, joint exterieur, bord arriere dessous (vers le fuselage), joint interieur
def _couv():
    """contour ferme ; le coin de la marche et celui de dessous sont de petits arrondis"""
    h = np.stack([_qh, v_a(_qh, A_ARR, "h")], 1); b = np.stack([_qb, v_a(_qb, a_bas(_qb), "b")], 1)[::-1]; P = np.concatenate([h, JO, b, tourv(Q_GLACE, float(v_a(Q_GLACE, a_bas(Q_GLACE), "b")[0]), float(v_a(Q_GLACE, A_ARR, "h")[0]))[1:-1]]); r = np.zeros(len(P)); r[len(h) - 1] = .30; r[len(h) + len(JO) - 1] = r[len(h) + len(JO)] = .45
    return np.array(adouci([tuple(p) for p in P], r, 20))
COUV = _couv()
def boucle_lisse(K, n, part=.55):
    """courbe fermee tres lisse (spline cubique periodique) par les places K, rendue en n places : parts egales de longueur (1 - part) et de virage (part), mesures sur la peau"""
    K = np.asarray(K, float); m = len(K); i = np.arange(m); h = np.linalg.norm(np.roll(K, -1, 0) - K, axis=1); g = np.roll(h, 1); A = np.zeros((m, m)); A[i, i] = 2 * (h + g); A[i, (i + 1) % m] += h; A[i, i - 1] += g; D = (np.roll(K, -1, 0) - K) / h[:, None]; Z = np.linalg.solve(A, 6 * (D - np.roll(D, 1, 0)))
    s = np.r_[0, np.cumsum(h)]; x = np.arange(4000) * s[-1] / 4000; j = np.clip(np.searchsorted(s, x, "right") - 1, 0, m - 1); k = (j + 1) % m; t = (x - s[j])[:, None]; H = h[j][:, None]; Q = K[j] + t * (D[j] - H / 6 * (2 * Z[j] + Z[k])) + t ** 2 * Z[j] / 2 + t ** 3 * (Z[k] - Z[j]) / (6 * H)
    X = pt(Q[:, 0], Q[:, 1]); E = np.roll(X, -1, 0) - X; l = np.linalg.norm(E, axis=1); E /= l[:, None]; v = np.arccos(np.clip((E * np.roll(E, 1, 0)).sum(1), -1, 1)); v = np.convolve(np.r_[v[-20:], v, v[:20]], np.ones(41) / 41, "valid"); W = np.r_[0, np.cumsum((1 - part) * l / l.sum() + part * v / v.sum())]; y = np.interp(np.arange(n) * W[-1] / n, W, np.arange(4001)); f = np.floor(y).astype(int) % 4000; return Q[f] + (y - np.floor(y))[:, None] * (np.roll(Q, -1, 0) - Q)[f]


# fenetre transparente en forme de cacahuete, bouts en oeuf [M] bord releve point par point dans N2PD (83 px/in), N960DH (19) et F-HAHF (EB237651, 13), une seule courbe lisse au mieux des trois : ecart moyen .03 in dans N2PD et N960DH, .06 in dans F-HAHF ; le plus grand .13 in dans N2PD et N960DH, .29 in dans F-HAHF (bout exterieur, ou N2PD et F-HAHF se contredisent de .2 in, et dessous cote fuselage, vu rasant).
# Rayons mesures sur la peau : 1,5 a 1,7 in au bout exterieur (arc de 1,2 a 3,2 in), 1,3 a 1,5 in au coin bas interieur
FEN = boucle_lisse([(235.264, -.298), (235.246, -.814), (235.205, -1.566), (235.297, -2.382), (235.629, -3.069), (236.135, -3.516), (236.781, -3.712), (237.632, -3.747), (238.578, -3.732), (239.557, -3.640), (240.648, -3.384), (241.365, -3.270), (241.932, -3.452), (242.446, -3.883), (243.044, -3.948), (243.708, -3.486), (244.441, -2.632), (244.994, -1.742), (245.304, -1.010), (245.406, -.477), (245.336, .018),
                    (245.117, .531), (244.774, 1.151), (244.195, 2.070), (243.495, 3.055), (242.667, 4.000), (241.807, 4.707), (241.241, 4.909), (240.879, 4.657), (240.622, 3.942), (240.342, 3.311), (239.872, 3.077), (239.158, 3.061), (238.353, 3.089), (237.604, 3.115), (236.767, 3.188), (236.070, 3.181), (235.581, 2.964), (235.277, 2.456), (235.145, 1.593), (235.189, .711), (235.242, .153)], 140)
def bornes_fen(q, C=None):
    """v haut et bas de la fenetre dans la section q (None dehors)"""
    C = FEN if C is None else C; A, B = C, np.roll(C, -1, 0); m = (A[:, 0] > q) != (B[:, 0] > q); v = A[m, 1] + (q - A[m, 0]) / (B[m, 0] - A[m, 0]) * (B[m, 1] - A[m, 1]); return (float(v.min()), float(v.max())) if len(v) >= 2 else None


def raies(C, trous, vs, q0, q1, dq, marge=.16, k=None):
    """lignes du maillage a v constant (fois k(q)), coupees aux bords du domaine (C et trous en (u, v)) ; q0 : premiere place, ou la liste des places"""
    L = []; q = np.asarray(q0, float) if np.ndim(q0) else np.arange(q0, q1 + dq * .5, dq)
    for v in vs:
        P = np.stack([-q, v * (k(q) if k else 1.0) + 0 * q], 1); g = T.dedans(P, C) & (T.distance(P, C) > marge)
        for t in trous: g &= ~T.dedans(P, t) & (T.distance(P, t) > marge)
        bon = lambda p: bool(T.dedans(p[None], C)[0]) and T.distance(p[None], C)[0] > marge and all(not T.dedans(p[None], t)[0] and T.distance(p[None], t)[0] > marge for t in trous)
        for i in np.split(np.arange(len(q)), np.nonzero(np.diff(g.astype(int)))[0] + 1):
            if not g[i[0]] or len(i) < 2: continue
            l = [p for p in P[i]]
            for bout, j in ((0, i[0] - 1), (-1, i[-1] + 1)):      # les bouts sont pousses jusqu'a la marge du bord : pas de grande facette en travers du nez
                if not 0 <= j < len(q): continue
                a, b = l[bout], P[j]
                for _ in range(12): m = (a + b) / 2; a, b = (m, b) if bon(m) else (a, m)
                if np.linalg.norm(a - l[bout]) > .35 * dq: l = [a] + l if bout == 0 else l + [a]
                else: l[bout] = a
            L.append(np.array(l))
    return L


# ================================================================== 3. WINGLET
def retourne(P, T_, pli, carte):
    """echange les diagonales : entre les deux d'un quadrilatere, garde celle le long de laquelle la normale tourne le moins (longueur comprise). Dans la carte (q, v), tres oblique au coude, le mailleur posait ses diagonales en travers du creux : les reflets y faisaient des V"""
    X, N = carte.point(P), carte.normale(P); T_ = [list(map(int, t)) for t in T_]; cout = lambda a, b: np.linalg.norm(N[a] - N[b]) * np.linalg.norm(X[a] - X[b]) + 1e-4 * np.linalg.norm(X[a] - X[b]); aire = lambda a, b, c: (P[b][0] - P[a][0]) * (P[c][1] - P[a][1]) - (P[b][1] - P[a][1]) * (P[c][0] - P[a][0])
    def finesse(a, b, c):
        l = sorted((np.linalg.norm(X[a] - X[b]), np.linalg.norm(X[b] - X[c]), np.linalg.norm(X[c] - X[a]))); return np.linalg.norm(np.cross(X[b] - X[a], X[c] - X[a])) / max(l[2], 1e-9) ** 2
    E = {}
    for i, t in enumerate(T_):
        for k in range(3): E[t[k], t[(k + 1) % 3]] = i
    for tour in range(12):
        n = 0
        for (a, b), i in list(E.items()):
            if a > b or E.get((a, b)) != i or (b, a) not in E or (pli[a] and pli[b]): continue
            j = E[b, a]; c = next(k for k in T_[i] if k not in (a, b)); d = next(k for k in T_[j] if k not in (a, b))
            if (c, d) in E or (d, c) in E or cout(c, d) > .97 * cout(a, b): continue
            s = 1e-3 * max(abs(aire(a, b, c)), abs(aire(b, a, d)))
            if aire(a, d, c) <= s or aire(d, b, c) <= s or min(finesse(a, d, c), finesse(d, b, c)) < min(.10, finesse(a, b, c), finesse(b, a, d)): continue
            T_[i], T_[j] = [a, d, c], [d, b, c]; del E[a, b], E[b, a]; E[a, d] = E[d, c] = E[c, a] = i; E[d, b] = E[b, c] = E[c, d] = j; n += 1
        if not n: break
    return np.array(T_, int)


def tole_espace(nom, carte, *a, **k):
    """T.tole, diagonales choisies dans l'espace"""
    base = T.triangule
    def tri(*x, **y): P, F, b, pl = base(*x, **y); return P, retourne(P, F, pl if len(k.get("pliures", ())) else np.zeros(len(P), bool), carte), b, pl
    T.triangule = tri
    try: return T.tole(nom, carte, *a, **k)
    finally: T.triangule = base


LQ = np.stack([-LIM[:, 0], LIM[:, 1]], 1); _i = int(np.argmin(np.abs(LQ[:, 1]))); _n = np.nonzero(LQ[:, 0] <= Q_BOUDIN - .02)[0]; LIM_H, LIM_B = LQ[:_n[0] + 1], LQ[_n[-1]:]      # moitie dessus (bord de fuite -> coin du boudin) et dessous (coin -> bord de fuite)
def ecarte(L, d):
    """decale une ligne ouverte (q, v) de d vers le bout d'aile"""
    P = T.decale(uvq(L), d, False); P2 = T.decale(uvq(L), -d, False); P = P if P[:, 0].mean() < P2[:, 0].mean() else P2; return uvq(P)


A_COIN, B_COIN = .90, .42                              # coin avant du sommet : arrondi de .9 in le long de la crete et .6 in le long du bord d'attaque [M] F-HEGM, F-HAHF
def epaisseur(q, f): return np.linalg.norm(pt(q, -f * S._long(q)[0]) - pt(q, f * S._long(q)[1]), axis=-1)
def q_sommet(f, coque=True):
    """crete du sommet a la fraction f de la section (0 bord d'attaque, 1 bord de fuite) ; coque : pied du chant bombe"""
    f = np.asarray(f, float); s = np.minimum(f * 9.7 / A_COIN, 1); c = B_COIN * (1 - np.sqrt(np.maximum(1 - (1 - s) ** 2, 0))); q = QS - .55 * f ** 2.2 - c; return q - (.17 * epaisseur(q, f) if coque else 0)


FS = np.array([0, .0015, .005, .012, .035, .07, .115, .17, .25, .34, .45, .56, .68, .8, .9, 1.0])


def grille_bdf(q0, q1):
    """places le long du bord de fuite, assez serrees pour que le mailleur n'ajoute aucun point entre elles : la longueur de section varie vite (2,5 pour 1) dans le coude, un point ajoute en ligne droite depasserait de 1,5 mm"""
    q = lin(q0, q1, 600); a, b = S._long(q); d = np.maximum(1 / 1.02, np.maximum(np.abs(np.gradient(a, q)), np.abs(np.gradient(b, q))) / 1.86) * (1 + .75 * S.lisse(q, 240.6, 241.6) * (1 - S.lisse(q, 246.4, 248.0))); L = np.r_[0, np.cumsum((d[1:] + d[:-1]) / 2 * np.diff(q))]; return np.interp(lin(0, L[-1], int(math.ceil(L[-1])) + 1), L, q)


def contour_winglet():
    e = .015; h, b = ecarte(LIM_H, .03), ecarte(LIM_B, .03); h[-1] = (Q_BOUDIN, h[-1, 1]); b[0] = (Q_BOUDIN, b[0, 1]); h[0, 1], b[-1, 1] = -S._long(h[0, 0])[0], S._long(b[-1, 0])[1]
    bh = np.stack([lin(Q_BOUDIN, Q_GLACE, 5)[:-1], v_a(lin(Q_BOUDIN, Q_GLACE, 5)[:-1], A_ARR, "h")], 1); bb = np.stack([lin(Q_BOUDIN, Q_GLACE, 5)[:-1], v_a(lin(Q_BOUDIN, Q_GLACE, 5)[:-1], a_bas(lin(Q_BOUDIN, Q_GLACE, 5)[:-1]), "b")], 1)
    k = int(np.argmin(np.abs(COUV[:, 0] - Q_GLACE) + 100 * (np.arange(len(COUV)) < 9))); c = uvq(T.decale(T.direct(uvq(COUV)), e)); s = COUV if T.aire(uvq(COUV)) > 0 else COUV[::-1]      # couverture decalee de e vers l'exterieur, parcourue dans son propre sens
    c = c if T.aire(uvq(COUV)) > 0 else c[::-1]; m = (np.abs(COUV[:, 0] - Q_GLACE) > .01) | (np.arange(len(COUV)) == 0); fin = np.nonzero(m)[0][-1]; c = c[:fin + 2]; c[0, 0] = c[-1, 0] = Q_GLACE
    qt = np.r_[lin(h[0, 0], 252, 14)[1:], lin(252, q_sommet(1.0), 14)[1:]]; su, sl = S._long(qt); qs = q_sommet(FS); a, z = S._long(qs)
    haut = np.concatenate([np.stack([qs, FS * z], 1)[::-1], np.stack([qs, -FS * a], 1)[1:]]); mont = np.stack([grille_bdf(b[-1, 0], float(q_sommet(1.0)))[1:-1]] * 2, 1); mont[:, 1] = S._long(mont[:, 0])[1]; desc = np.stack([mont[::-1, 0]] * 2, 1); desc[:, 1] = -S._long(desc[:, 0])[0]
    return np.concatenate([h, bh + [0, -e], c, (bb + [0, e])[::-1], b, mont, haut, desc])


def kv(q): return np.interp(q, [242, 247, 252, 258, 266], [1.0, .72, .50, .40, .33])      # les rangs du bord d'attaque se resserrent vers le sommet


# places des lignes : serrees dans le coude, ou le bord d'attaque avance de 3 a 4 in par place, larges sur la partie droite
QW = np.r_[np.arange(231.2, 244.3, 1.05), np.arange(244.6, 249.9, .525), 250.4, 251.3, 252.4, 253.7, 255.2, 257.0, 259.0, 261.2, 263.4, 265.4, 266.4]; QC = np.arange(243.6, 251.0, .6)


def winglet():
    C = uvq(contour_winglet()); C = T.propre(C, .02); L = raies(C, [], np.r_[-RV[1:9][::-1], 0, RV[1:9]], QW, None, .7, .135, kv) + raies(C, [], -np.array([4.4, 5.4, 6.5, 7.7, 9.0, 10.4, 11.9, 13.6, 15.5]), np.r_[np.arange(235.6, 239.0, .7), np.arange(239.4, 251.2, .42)], None, .5, .3, lambda q: np.interp(q, [242, 247, 252], [1.0, .82, .70])); q = lin(241.4, 252.0, 12); pl = np.stack([-q, S._long(q)[1] - np.interp(q, MEPLAT[:, 0], MEPLAT[:, 1])], 1)
    # la pliure du pan coupe commence et finit a plus de .15 in du bord de fuite : plus pres, le mailleur la prendrait pour un point du contour et ouvrirait une entaille
    return tole_espace("SAUMON_WINGLET", Carte(True), C, d0=-.05, maille=(1.05, 1.9), biseau=.012, fin=PEINT, dos=False, aretes=L, pliures=[pl], bord=(1.1, 2.0))


def sommet():
    """chant bombe du sommet, tangent aux deux faces"""
    f = FS[1:]; q = q_sommet(f); su, sl = S._long(q); A, B = pt(q, -f * su), pt(q, f * sl); M, D = (A + B) / 2, (B - A) / 2; up = pt(q + .05, -f * su) - pt(q - .05, -f * su); up /= np.linalg.norm(up, axis=1, keepdims=True); h = (q_sommet(f, False) - q)[:, None]; ph = lin(0, math.pi, 9)
    V = np.stack([M - D * math.cos(p) + up * h * math.sin(p) for p in ph], 1); V[:, 0], V[:, -1] = pt(q - .017, -f * su), pt(q - .017, f * sl);      # le pied couvre le petit biseau du bord de la peau
    n, m = V.shape[:2]; N = np.cross(np.gradient(V, axis=0), np.stack([D * math.sin(p) + up * h * math.cos(p) for p in ph], 1)); N /= np.maximum(np.linalg.norm(N, axis=2, keepdims=True), 1e-12); N *= np.sign((N[:, m // 2] * up).sum(1))[:, None, None]; F, NN, UV = [], [], []; s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(M, axis=0), axis=1))]; w = np.concatenate([np.zeros((n, 1)), np.cumsum(np.linalg.norm(np.diff(V, axis=1), axis=2), 1)], 1)
    for i in range(n - 1):
        for j in range(m - 1):
            c = [(i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j)]; t = np.cross(V[c[1]] - V[c[0]], V[c[3]] - V[c[0]]); c = c if t @ (N[c[0]] + N[c[2]]) > 0 else c[::-1]; F.append([a * m + b for a, b in c]); NN += [N[a, b] for a, b in c]; UV += [(300 + s[a], w[a, b] - w[a, -1] / 2) for a, b in c]
    P0 = pt(np.array([q_sommet(0.0)]), np.array([0.0]))[0]; k = n * m      # eventail du pied du coin avant
    for j in range(m - 1):
        c = [(0, j), (0, j + 1)]; t = np.cross(V[0, j + 1] - V[0, j], P0 - V[0, j]); c = c if t @ N[0, j] > 0 else c[::-1]; F.append([c[0][1], c[1][1], k]); NN += [N[0, c[0][1]], N[0, c[1][1]], (N[0, j] + N[0, j + 1]) / 2]; UV += [(300, w[0, c[0][1]] - w[0, -1] / 2), (300, w[0, c[1][1]] - w[0, -1] / 2), (300 - np.linalg.norm(P0 - V[0, 0]), 0)]
    o = T._objet("SAUMON_SOMMET", np.vstack([V.reshape(-1, 3), P0]), F, NN, UV, [PEINT] * len(F)); o["ouvert"] = 1; return o


def nappe(P, fin, vers=None, dec=0.0):
    """grille (n, m, 3) -> Piece ouverte orientee du cote du vecteur (ou du champ) vers"""
    P = np.asarray(P, float); n, m = P.shape[:2]; Li = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=2).mean(1))]; Lj = np.concatenate([np.zeros((n, 1)), np.cumsum(np.linalg.norm(np.diff(P, axis=1), axis=2), 1)], 1); F, UV = [], []
    for i in range(n - 1):
        for j in range(m - 1):
            c = [(i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j)]; X = [P[k] for k in c]; t = np.cross(X[2] - X[0], X[3] - X[1])
            if vers is not None and t @ (vers[i, j] if np.ndim(vers) == 3 else np.asarray(vers, float)) < 0: c = c[::-1]
            F.append([a * m + b for a, b in c]); UV.append([(dec + Lj[a, b], Li[a]) for a, b in c])
    p = Piece().ajoute(P.reshape(-1, 3), F, UV, fin); p.sens = True; return p


def bord_fuite():
    """chant du bord de fuite (3,3 mm) : il ferme la fente entre les tranches des deux peaux, pris dans leur epaisseur"""
    q = grille_bdf(float(ecarte(LIM_B, .03)[-1, 0]), float(q_sommet(1.0))); q[0], q[-1] = 239.95, q[-1] + .05; su, sl = S._long(q); A, B = pt(q, -su), pt(q, sl); t = (A - pt(q, -su + .2)); t /= np.linalg.norm(t, axis=1, keepdims=True); d = (B - A); return nappe(np.stack([A - .022 * t + .28 * d, B - .022 * t - .28 * d], 1), PEINT, (0, 0, -1))


# ================================================================== 4. PIECE DE BORD D'ATTAQUE, CADRE, GLACE
def bord():
    q = lin(Q_BOUDIN, Q_GLACE - .02, 5); C = np.concatenate([np.stack([q, v_a(q, A_ARR, "h")], 1), tourv(Q_GLACE - .02, float(v_a(Q_GLACE, A_ARR, "h")[0]), float(v_a(Q_GLACE, a_bas(Q_GLACE), "b")[0]))[1:-1], np.stack([q, v_a(q, a_bas(q), "b")], 1)[::-1], tourv(Q_BOUDIN, float(v_a(Q_BOUDIN, a_bas(Q_BOUDIN), "b")[0]), float(v_a(Q_BOUDIN, A_ARR, "h")[0]))[1:-1]]); C = uvq(C)
    return T.tole("SAUMON_BORD", BOUT, C, d0=-.05, maille=(1.3, 1.5), biseau=.012, fin=PEINT, fin_dos=NOIR, aretes=raies(C, [], np.r_[-RV[1:10][::-1], 0, RV[1:10]], 231.7, 234.0, 1.1, .3), bord=(1.3, 1.6))


def cadre():
    C = T.decale(T.direct(uvq(COUV)), -.018); W = uvq(FEN); return tole_espace("SAUMON_CADRE", BOUT, C, [W], d0=-.024, maille=(1.0, 1.35), biseau=.007, fin=PEINT, dos=False, aretes=raies(C, [W], np.r_[-RV[1:11][::-1], 0, RV[1:11]], 235.0, 245.6, .6, .135), bord=(.9, 1.4))


def glace():
    C = T.decale(T.direct(uvq(FEN)), .25); C = C[::2]; return T.tole("SAUMON_GLACE", BOUT, C, d0=-.06, d1=-.028, maille=(.85, 1.1), biseau=.01, fin="verre_feu", fin_dos="verre_feu", dos=False, aretes=raies(C, [], np.r_[-RV[1:9][::-1], 0, RV[1:9]], 235.6, 245.2, .8, .2), bord=(.8, 1.2))


def ruban(L, d, e=.12, bord=(1.0, 2.0), ferme=False, fin="joint_noir", sens=1):
    """bande de mastic de largeur 2e sous un joint, a la profondeur d ; une seule face, on ne la voit que par la fente"""
    C = T.serre(T.propre(T.direct(uvq(L))) if ferme else uvq(L), *bord, ferme); W = T._dehors(C, ferme); X = np.stack([BOUT.point(C - e * W, d), BOUT.point(C + e * W, d)], 1); N = BOUT.normale(C)[:, None]
    if ferme: X, N = np.concatenate([X, X[:1]]), np.concatenate([N, N[:1]])
    return nappe(X, fin, np.broadcast_to(sens * N, X.shape))


def fonds_joints():
    """fonds des joints : filet noir tres fin partout, aussi autour de la glace et derriere la piece peinte [M] N960AH, F-HAHF (feu droit), N961PG : trait sombre et net sur toutes les peintures ; un mastic pale faisait un trait blanc sur l'avion noir. Les deux rubans noirs s'arretent ou la peau de l'aile s'arrete, a la baie de l'aileron : derriere, le bout d'aile montre sa tranche et sa nervure blanche [P] OE-EKZ"""
    def devant(L, a0):                                 # partie de la ligne en avant du bras a0, coupee juste a a0
        a = pt(L[:, 0], L[:, 1])[:, 2]; g = a >= a0; k = int(np.nonzero(g[1:] != g[:-1])[0][0]); return np.concatenate([L[:k + 1][g[:k + 1]], [L[k] + (a0 - a[k]) / (a[k + 1] - a[k]) * (L[k + 1] - L[k])], L[k + 1:][g[k + 1:]]])
    lh, lb = devant(LIM_H, -164.90), devant(LIM_B, -161.20)
    X = pt(LIM_H[:, 0], LIM_H[:, 1]); o = np.argsort(X[:, 2]); b = lin(-160.8, -162.4, 4); court = np.stack([np.interp(b, X[o, 2], LIM_H[o, k]) for k in (0, 1)], 1)      # meme ruban retourne vers le bas : par la fente de l'aileron on voyait le ciel
    p = [ruban(lh, -.066, .14), ruban(court, -.070, .14, sens=-1), ruban(lb, -.066, .14), ruban(COUV, -.054, .13, (1.0, 1.6), True)]
    for a, f in ((lambda q: A_ARR + 0 * q, "h"), (a_bas, "b")): q = lin(Q_BOUDIN - .05, Q_GLACE + .1, 5); p.append(ruban(np.stack([q, v_a(q, a(q), f)], 1), -.054, .12))
    vh, vb = (float(v_a(Q_BOUDIN, f(230.7) - .3, c)[0]) for f, c in ((G.BOUDIN_H, "h"), (G.BOUDIN_B, "b"))); p.append(ruban(tourv(Q_BOUDIN - .02, vh, vb), -.058, .18, (1.0, .6)))
    for a, b in ((LIM_H[-1, 1] - .16, vh + .12), (vb - .12, LIM_B[0, 1] + .16)): v = lin(a, b, 5); p.append(ruban(np.stack([np.full(5, Q_BOUDIN - .015), v], 1), -.062, .15))      # du boudin au coin de la limite : on voyait au travers sur 6 cm, dessus et dessous
    p = somme(p); p.sens = True; return p


# ================================================================== 5. COMPARTIMENT NOIR, CLOISON
FENX = uvq(T.decale(T.direct(uvq(FEN)), .28))          # bord de l'ouverture du compartiment, cache sous le cadre


def serre_nez(v0, v1, n):
    """n places de v0 a v1, resserrees autour du bord d'attaque (v = 0)"""
    v = lin(v0, v1, 200); w = 1 + 3.5 * np.exp(-(v / 1.1) ** 2); L = np.r_[0, np.cumsum((w[1:] + w[:-1]) / 2)]; return np.interp(lin(0, L[-1], n), L, v)


def compartiment():
    """coque interieure noire : levre continue sous le bord de la fenetre, puis peau interieure et paroi arriere ; elle deborde des deux bouts de la fenetre. On ne voit jamais l'interieur de l'aile."""
    C = T.direct(uvq(FEN)); W = T._dehors(C, True); m = BOUT.normale(C)      # memes sommets que le bord du cadre : pas de jour entre les deux
    A = np.stack([BOUT.point(C + r * W, d) for r, d in ((-.03, -.066), (.30, -.080), (.62, -.235))]); A = np.concatenate([A, A[:, :1]], 1); V = np.concatenate([-m, -m[:1]]); c0 = A[0, :-1].mean(0); k = c0 - A[1]; k = k / np.linalg.norm(k, axis=1, keepdims=True) + V; p = nappe(A, NOIR, np.stack([V, k])[:, :-1])      # paroi evasee : elle ferme le jour entre la courbe de la fenetre et les pans de la coque
    q0, q1 = FENX[:, 0].min(), FENX[:, 0].max(); ar = lambda q: np.interp(q, [235, 239.8, 241.0, 245.4], [-139.75, -139.95, -142.95, -143.15]); R = []
    q = np.r_[233.7, 234.3, q0 + .02, q0 + .12, q0 + .30, q0 + .62, 236.1, 237.4, 238.8, 240.0, 241.0, 242.0, 243.2, 244.2, q1 - .42, q1 - .16, q1 - .02, 246.05]; m0, m1 = FENX[FENX[:, 0].argmin(), 1], FENX[FENX[:, 0].argmax(), 1]
    for x in q:
        b = bornes_fen(x, FENX) or ((m0 - .03, m0 + .03) if x < 240 else (m1 - .03, m1 + .03)); a = float(ar(x)); vh, vb = float(v_a(x, a, "h")[0]), float(v_a(x, a, "b")[0]); h0, b0 = max(b[0], vh + .6), min(b[1], vb - .6)
        H = pt(np.full(7, x), serre_nez(h0, vh, 7), -.17); B = pt(np.full(7, x), serre_nez(vb, b0, 7), -.17); R.append(np.concatenate([H, H[-1:] + (B[:1] - H[-1:]) * .5, B]))
    R = np.array(R); mil = R.mean(1, keepdims=True); p = p + nappe(R, NOIR, (mil - R)[:-1, :-1]); F = []; V = []
    for i, s in ((0, 1), (len(q) - 1, -1)): P = R[i]; m = P.mean(0); V.append(np.vstack([P, m])); k = len(P); F.append([(j, (j + 1) % k, k) for j in range(k)])
    for P, f, vers in zip(V, F, (1, -1)):
        g = [t if np.cross(P[t[1]] - P[t[0]], P[t[2]] - P[t[0]])[0] * vers > 0 else t[::-1] for t in f]; p = p + Piece().ajoute(P, g, [[(P[i][2] + 500 * vers, P[i][1]) for i in t] for t in g], NOIR)
    # seuil devant le phare : pan noir qui monte du bord bas de la fenetre jusque devant le cadre, dont il cache le bas [M] ligne relevee dans N2PD ; pente [E]
    x = lin(-3.05, 2.9, 7); B = np.stack([x, -1.455 - .046 * x, 0 * x + .05], 1) @ M_PHARE[:3, :3].T + M_PHARE[:3, 3]; q = B[:, 0]; A = pt(q, np.array([(bornes_fen(k) or (0, 2.6))[1] - .02 for k in q]), -.095)
    def sous(P): v = lin(-5, 6, 1101); S_ = pt(np.full(len(v), P[0]), v); i = int(np.argmin(((S_ - P) ** 2).sum(1))); return float((S_[i] - P) @ BOUT.normale(uvq([(P[0], v[i])]))[0])      # profondeur sous la peau
    C = np.array([b - max([.02] + [h for h in lin(.02, .22, 21) if sous(b - h * M_PHARE[:3, 1]) > .09]) * M_PHARE[:3, 1] for b in B]); p = p + nappe(np.stack([A, B, C]), NOIR, (0, 1, 1))      # le retour raccourcit au bout exterieur, ou la glace se releve : de .22 in partout, son coin la percait
    p.sens = True; return p


# repere commun de la cloison et du feu : X vers l'arriere, Y vers le haut, Z vers le bout ; origine au bord avant du socle, dans le plan de la cloison
# [M] pose du feu dans N2PD (38 points, 1,6 px) et F-HAHF (26 points, .2 px), ajustees ensemble ; le bord avant de la cloison, leve dans les deux photos, tombe dans ce meme plan (accord .06 in) et contre la glace
R_FEU = np.array([[.00155, -.14019, .99012], [-.05332, .98871, .14007], [-.99858, -.05301, -.00594]]); O_FEU = np.array([241.563, 4.396, -138.725])
U_C, V_C, AV = R_FEU[:, 2], R_FEU[:, 1], -R_FEU[:, 0]; O_C = O_FEU + .03 * U_C
ARC = np.array([(1.80, .72), (1.41, 1.42), (.84, 2.18), (.51, 2.51), (.27, 2.70), (.02, 2.85), (-.26, 2.95), (-.54, 2.99), (-.83, 2.96), (-1.08, 2.85), (-1.26, 2.67), (-1.39, 2.45), (-1.47, 2.2), (-1.53, 1.85)])      # bord avant (hauteur, avant) [M] : arc releve dans les deux photos, retenu a la face interieure de la glace
def dans_cloison(h, a, t=0.0): h, a = np.asarray(h, float), np.asarray(a, float); return O_C + h[..., None] * V_C + a[..., None] * AV + np.asarray(t, float)[..., None] * U_C


def section_cloison(d):
    """section de la peau (a la hauteur d) par le plan de la cloison, en (hauteur, avant), de l'arriere dessus a l'arriere dessous"""
    v = np.r_[lin(-8.5, -2, 9), lin(-1.6, 1.6, 13), lin(2, 8.5, 9)]; q = np.full(len(v), 241.5)
    for _ in range(12): q = q - (pt(q, v, d) - O_C) @ U_C
    X = pt(q, v, d) - O_C; return np.stack([X @ V_C, X @ AV], 1)


def cloison():
    s = section_cloison(-.13); c = np.array(courbe([tuple(x) for x in ARC], 3, False)); hh, hb = s[:9], s[-9:]; haut = [(float(np.interp(-a, -hh[::-1, 1], hh[::-1, 0])), a) for a in (-.3, -1.8, -4.2)]; bas = [(float(np.interp(-a, -hb[:, 1], hb[:, 0])), a) for a in (-4.2, -1.8, -.3)]
    k = (c[:, 0] < np.interp(-c[:, 1], -hh[::-1, 1], hh[::-1, 0], left=9)) & (c[:, 0] > np.interp(-c[:, 1], -hb[:, 1], hb[:, 0], left=-9)); c = c[k]; P = np.concatenate([haut[::-1], c, bas[::-1]]); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = V_C, AV, np.cross(V_C, AV), O_C; plaque = extrusion([tuple(x) for x in P], -.03, .03, fin="composite_noir").T(M)
    jonc = balaye([tuple(x) for x in dans_cloison(*np.concatenate([c[:-1:2], c[-1:]]).T)], .075, 6, "joint_noir"); trous = []      # jonc de caoutchouc en U sur la tranche avant ; deux rangs de trous
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]
    for r, dec in ((.24, 0), (.42, .5)):
        n = 15; x = (np.arange(n) + .3 + dec * .8) * L[-1] / n; Q = np.stack([np.interp(x, L, c[:, 0]), np.interp(x, L, c[:, 1])], 1); D = np.stack([np.interp(x + .05, L, c[:, 0]) - np.interp(x - .05, L, c[:, 0]), np.interp(x + .05, L, c[:, 1]) - np.interp(x - .05, L, c[:, 1])], 1); D /= np.linalg.norm(D, axis=1, keepdims=True); N = np.stack([D[:, 1], -D[:, 0]], 1); N = np.where(((Q * N).sum(1) > 0)[:, None], -N, N); Q = Q + r * N
        for sg in (1, -1): trous += [disque(.030, 6, "fond_vis").T(repere(X, sg * U_C, AV)) for X in dans_cloison(Q[:, 0], Q[:, 1], np.full(n, sg * .042))]
    return plaque, jonc, somme(trous)


def disque(r, n, fin, z=0.0):
    a = np.arange(n) * 2 * math.pi / n; V = np.stack([r * np.cos(a), r * np.sin(a), 0 * a + z], 1); p = Piece().ajoute(V, [tuple(range(n))], [[(x + 5, y + 5) for x, y, _ in V]], fin); p.sens = True; return p


# ================================================================== 6. VIS
def tete(d, fin="visserie", h=.0165, n=16):
    """tete fraisee cruciforme affleurante, creux de l'empreinte .006 in (la peau n'est pas percee dessous)"""
    r = d / 2; l, w = .62 * r, .15 * r; E = [(l, -w), (l, w), (w, w), (w, l), (-w, l), (-w, w), (-l, w), (-l, -w), (-w, -w), (-w, -l), (w, -l), (w, -w)]; C = cercle(0, 0, r, n); P = C + E[::-1]; tri = tessellate_polygon([[Vector((*x, 0)) for x in C], [Vector((*x, 0)) for x in E[::-1]]]); F, U = [], []
    for t in tri:
        s = (P[t[1]][0] - P[t[0]][0]) * (P[t[2]][1] - P[t[0]][1]) - (P[t[1]][1] - P[t[0]][1]) * (P[t[2]][0] - P[t[0]][0])
        if abs(s) > 1e-12: t = tuple(t) if s > 0 else tuple(t)[::-1]; F.append(t); U.append([P[i] for i in t])
    m = len(P); V = [(x, y, h) for x, y in P] + [(x, y, 0.0) for x, y in C] + [(x, y, h - .006) for x, y in E]; F += [(i, m + i, m + (i + 1) % n, (i + 1) % n) for i in range(n)]; U += [[(i * .1 + 3, .02), (i * .1 + 3, 0), (i * .1 + 3.1, 0), (i * .1 + 3.1, .02)] for i in range(n)]; k = m + n; q = len(F); F += [(k + 1, k + 4, k + 7, k + 10), (k, k + 1, k + 10), (k + 11, k, k + 10)][:0] + [tuple(k + i for i in range(12))]; U += [[(x + 6, y) for x, y in E]]
    p = Piece().ajoute(V, F, U, [fin] * q + ["fond_vis"]); p.sens = True; return p


def coupelle(n=14, k=1.0, m=9):
    """rondelle cuvette (14,5 mm) affleurante et sa vis cruciforme, brun bronze [M] N2PD, N960DH, F-HAHF ; k : echelle"""
    r = revolution([(.002, .285 * k), (.013, .268 * k), (.0105, .182 * k)] if n > 12 else [(.003, .285 * k), (.0115, .182 * k)], n, "vis_bronze"); r.sens = True; return r + RB.tete_croix(.36 * k, "vis_bronze", .0175, m, -.006)


def pose(P, d=0.0, carte=BOUT): return T.reperes(carte, uvq(P), d)
# places [M] : N2PD, rendu officiel et F-HAHF concordent a .4 in ; dessous : N2PD seulement
VIS_BORD = [(231.33, -2.54), (231.12, -5.36), (231.2, 1.5), (231.2, 4.6)]
VIS_GLACE = [(234.88, -3.12), (234.98, -6.25), (240.16, -5.8), (240.85, -7.42), (244.9, -3.27), (234.88, 1.95), (234.95, 4.75), (243.76, 4.12), (239.25, 5.15), (240.62, 6.2)]


def vis_joint():
    a = np.asarray(G.VIS_SAUMON); P = []
    for f in "hb":
        L = LIM_H if f == "h" else LIM_B; X = pt(L[:, 0], L[:, 1]); o = np.argsort(X[:, 2]); g = lambda b: np.interp(b, X[o, 2], L[o, 0]); pente = (g(a + .4) - g(a - .4)) / .8; q = g(a) + .36 * np.sqrt(1 + pente ** 2) + .05 * np.isclose(a, a[5]); P += list(zip(q, v_a(q, a, f)))      # .36 perpendiculairement au joint, oblique a l'avant
    g = np.isclose(np.resize(a, len(P)), a[5]); return T.seme(coupelle(12, 1.0, 8), pose([p for p, i in zip(P, g) if not i])) + T.seme(coupelle(14, 1.2, 9), pose([p for p, i in zip(P, g) if i]))      # memes rondelles cuvettes ; la sixieme est plus grande [M] N2PD, face interieure du winglet

# ================================================================== 7. PHARE D'ATTERRISSAGE ET DE ROULAGE Whelen 71674 (cotes relevees au mm sur la vue de face)
# repere du bloc : X vers le bout d'aile, Y vers le haut, Z vers l'avant, origine au centre de la face avant. Place [M] : six vis dans N2PD (1,5 px) et bords du cadre dans F-HAHF, cameras ajustees ensemble
C_PHARE, LACET, SITE, ROULIS = np.array([238.073, 3.910, -137.254]), 1.92 * RAD, -1.05 * RAD, 7.39 * RAD


def rep_phare():
    n = np.array([-math.sin(LACET) * math.cos(SITE), math.sin(SITE), math.cos(LACET) * math.cos(SITE)]); x = np.cross([0, 1.0, 0], n); x /= np.linalg.norm(x); y = np.cross(n, x); c, s = math.cos(ROULIS), math.sin(ROULIS); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = x * c + y * s, y * c - x * s, n, C_PHARE; return M


M_PHARE = rep_phare(); mmf = lambda x, y: ((x - 68.6) * MM, (41.25 - y) * MM)      # mm depuis le coin haut gauche de la face -> repere du bloc
FENETRES, VIS_PH, COL, RANG = [(4.1, 46.2), (49.7, 90.7), (93.6, 134.3)], (24.0, 69.0, 113.0), (13.6, 34.6, 58.9, 79.5, 102.7, 123.0), (19.4, 40.4, 60.8)
FOND_PH = -5.0 * MM


def fenetre_phare(k):
    """contour d'une fenetre : coins arrondis, encoche demi-ronde autour de la vis du haut et de celle du bas"""
    x0, x1 = FENETRES[k]; xv = VIS_PH[k]; P = []; lobe = [(-7.6, .04), (-6.4, .9), (-5.4, 2.9), (-3.0, 4.9), (0, 5.6), (3.0, 4.9), (5.4, 2.9), (6.4, .9), (7.6, .04)]
    for cx, cy, a in ((x0 + 3.5, 10.0, 180), (x1 - 3.5, 10.0, 270), (x1 - 3.5, 72.9, 0), (x0 + 3.5, 72.9, 90)):
        P += [(cx + 3.5 * math.cos((a + t) * RAD), cy + 3.5 * math.sin((a + t) * RAD)) for t in (0, 45, 90)]
        if a == 180: P += [(xv + e, 6.5 + h) for e, h in lobe]
        if a == 0: P += [(xv - e, 76.4 - h) for e, h in lobe]
    return [mmf(*p) for p in P]


def phare_boitier():
    f = "jante_argent"; avant = bloc(rect(137.2 * MM, 82.5 * MM, 8 * MM, pas=30), -9 * MM, 0, .022, "cadre_porte_gris", trous=[fenetre_phare(k) for k in range(3)]); k = [i for i, a in enumerate(avant.f) if not all(avant.v[j, 2] < -8.9 * MM for j in a)]; avant.f, avant.uv, avant.m = [avant.f[i] for i in k], [avant.uv[i] for i in k], [avant.m[i] for i in k]; avant = propre(avant)      # dos du cadre noye dans le boitier : retire
    p = avant + bloc(rect(131 * MM, 76.5 * MM, 7 * MM, pas=45), -33 * MM, -8.2 * MM, 0, f) + bloc(rect(62 * MM, 60 * MM, 5 * MM, pas=90), -55.6 * MM, -32.4 * MM, .03, f)
    return p.T(M_PHARE)


def phare_optique():
    """fonds des trois fenetres, dix-huit lentilles moulees a cylindre central, stries de la fenetre du milieu"""
    p = Piece(); z = FOND_PH
    for k, (x0, x1) in enumerate(FENETRES):
        (a, b), (c, d) = mmf(x0 - 1.5, 78.5), mmf(x1 + 1.5, 4.4); q = Piece().ajoute([(a, b, z), (c, b, z), (c, d, z), (a, d, z)], [(0, 1, 2, 3)], [[(a, b), (c, b), (c, d), (a, d)]], "phare_platine"); p = p + q
    f = ["lentille_phare", "joint_blanc", "gris_boitier", "phare_platine"]; cl = revolution([(-5.4 * MM, 9.9 * MM), (-1.8 * MM, 9.3 * MM), (-.45 * MM, 5.3 * MM), (-2.8 * MM, 3.9 * MM), (-3.0 * MM, 0)], 16, fins=f); mi = revolution([(-5.4 * MM, 9.9 * MM), (-2.8 * MM, 9.3 * MM), (-1.5 * MM, 5.3 * MM), (-3.4 * MM, 3.9 * MM), (-3.6 * MM, 0)], 16, fins=f)
    for l in (cl, mi): l.m = ["lentille_phare" if a == "joint_blanc" and k % 2 else a for k, a in enumerate(l.m)]      # optiques a facettes : une sur deux renvoie la lumiere
    c = 2.0 * MM; puce = Piece().ajoute([(-c, -c, -3.35 * MM), (c, -c, -3.35 * MM), (c, c, -3.35 * MM), (-c, c, -3.35 * MM)], [(0, 1, 2, 3)], [[(-c, -c), (c, -c), (c, c), (-c, c)]], "led_jaune"); mi = mi + puce
    for i, x in enumerate(COL):
        for y in RANG: p = p + (mi if i in (2, 3) else cl).T(tra(*mmf(x, y), 0))
    x0, x1 = FENETRES[1]; n = 20; pas = (x1 - x0) / n; yb, yh = mmf(0, 77.5)[1], mmf(0, 5.4)[1]
    for i in range(n):
        x = mmf(x0 + (i + .5) * pas, 0)[0]; w = .20 * MM; za, zb = -1.05 * MM, -.70 * MM; V = [(x - 2.2 * w, yb, za), (x, yb, zb), (x + 2.2 * w, yb, za), (x - 2.2 * w, yh, za), (x, yh, zb), (x + 2.2 * w, yh, za)]; F = [(0, 1, 4, 3), (1, 2, 5, 4)]; p.ajoute(V, F, [[(V[j][0] + 20 + i, V[j][1]) for j in f] for f in F], "lentille_phare")
    p.sens = True; return p.T(M_PHARE)


def garde(p): p.sens = True; return p


def phare_vis(): return garde(T.seme(tete(.27, "visserie", .012, 10), [M_PHARE @ tra(*mmf(x, y), 0) @ rot("Z", a) for x, y, a in ((24, 5.6, 20), (69, 5.6, 65), (113, 5.6, 40), (24, 77.5, 10), (69, 77.5, 50), (113, 77.5, 80))]))
def pastille(r, n, fin, z=0.0): return disque(r, n, fin, z)


def lumiere_phare(cols, r, fin, z): return garde(somme([pastille(r * MM, 8, fin, z * MM).T(M_PHARE @ tra(*mmf(COL[i], y), 0)) for i in cols for y in RANG]))


# ================================================================== 8. FEU DE POSITION ET A ECLATS Whelen 71170 (plan cote du constructeur)
# repere du bloc : X vers l'arriere depuis le bord avant du socle, Y largeur (vers le haut), Z hauteur (vers le bout d'aile) ; socle pose sur la face exterieure de la cloison
def rep_nav():
    M = np.eye(4); M[:3, :3], M[:3, 3] = R_FEU, O_FEU; return M


M_NAV = rep_nav(); TH = math.atan2(1.85 - .21, .44)      # inclinaison de la carte avant : 75 deg
M_INC = np.eye(4); M_INC[:3, 0], M_INC[:3, 1], M_INC[:3, 2], M_INC[:3, 3] = (0, -1, 0), (math.cos(TH), 0, math.sin(TH)), (-math.sin(TH), 0, math.cos(TH)), (1.0, 0, .21)      # X = largeur, Y = le long de la carte, Z = normale
M_INC[:3, 0] = np.cross(M_INC[:3, 1], M_INC[:3, 2])
POSITION = [(.185, .648), (.185, .324), (.36, 0), (.185, -.324), (.185, -.648)]      # rangs corriges sur les photos (au plus .06 in du plan)
ECLATS_INC = [(.735, z) for z in (-.648, -.324, 0, .324, .648)] + [(1.15, z) for z in (-.486, -.162, .162, .486)] + [(1.54, z) for z in (-.324, 0, .324)]
ECLATS_DESSUS = [(x, z) for x in (1.90, 2.25, 2.60, 2.95) for z in (-.324, 0, .324)]; RECO = [(3.28, (i - 2.5) * .152) for i in range(6)]      # rangee avancee de .16 in par rapport au plan [M] N2PD .22 in, F-HAHF .12 in
PLOTS = [(.10, -.15), (.485, .70), (.485, .485), (.485, .27), (.485, -.30), (.485, -.51), (.485, -.73), (1.445, .58), (1.445, -.57)]; EP_C, H_DES = .05, 1.86      # petits composants ronds de la carte avant [M] N2PD


def reperes_diodes(genre):
    if genre == "position": return [M_NAV @ M_INC @ tra(z * M_INC[1, 0], s, EP_C) for s, z in POSITION] + [M_NAV @ tra(.55, 0, .19)]
    if genre == "eclat": return [M_NAV @ M_INC @ tra(z * M_INC[1, 0], s, EP_C) for s, z in ECLATS_INC] + [M_NAV @ tra(x, z, H_DES + EP_C) for x, z in ECLATS_DESSUS]
    return [M_NAV @ tra(x, z, H_DES + EP_C) for x, z in RECO]


def diode(fin_puce="led_jaune"):
    """support carre (presque jointif avec ses voisins), dome clair a huit pans, puce"""
    a, h = .150, .03; V = [(-a, -a, 0), (a, -a, 0), (a, a, 0), (-a, a, 0), (-a, -a, h), (a, -a, h), (a, a, h), (-a, a, h)]; F = [(4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]; p = Piece().ajoute(V, F, [[(V[i][0] + (0 if k == 0 else k), V[i][1] if k == 0 else V[i][2]) for i in f] for k, f in enumerate(F)], ["gris_boitier"] + ["noir_brillant"] * 4)
    p = p + revolution([(h, .112), (h + .034, .088), (h + .040, 0)], 8, fins=["lentille_phare", "gris_boitier"]); c = .036; z = h + .044; return p.ajoute([(-c, -c, z), (c, -c, z), (c, c, z), (-c, c, z)], [(0, 1, 2, 3)], [[(-c, -c), (c, -c), (c, c), (-c, c)]], fin_puce)


H_SOC = .215      # face du socle au-dessus du plan de la cloison [M] : triangulee sur les deux vis (x .63, z .22) ; sur le plan du constructeur elle est a .43, le bas du socle est donc encastre dans la cloison
def nav_corps():
    f = "jante_argent"; n = 10; D = [(.885 - .80 * math.cos(t), .87 * math.sin(t)) for t in lin(-math.pi / 2, math.pi / 2, n + 1)] + [(1.30, .87), (1.30, -.87)]
    p = bloc(D, -.02, H_SOC, .02, f, trous=[rect(.74, .47, .03, .49, 0, 90)])
    N = []      # corps moule : pris entre le socle et la carte du dessus, flancs rentrants, dos incline de 20 deg
    for h, x0, x1, w in ((-.02, 1.04, 2.82, .87), (.38, 1.045, 3.24, .87), (1.0, 1.21, 3.45, .80), (1.55, 1.355, 3.62, .64), (1.86, 1.44, 3.66, .55)): r = .30 * w / .87; N.append([(x0, -w, h)] + [(x1 - r + r * math.cos(t * RAD), -w + r + r * math.sin(t * RAD), h) for t in (-90, -45, 0)] + [(x1 - r + r * math.cos(t * RAD), w - r + r * math.sin(t * RAD), h) for t in (0, 45, 90)] + [(x0, w, h)])
    N = np.array(N); k, m = N.shape[:2]; V = N.reshape(-1, 3); F = [(i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j) for i in range(k - 1) for j in range(m)]; L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.vstack([N[1], N[1][:1]]), axis=0), axis=1))]; UV = [[(L[j], N[i, 0, 2]), (L[j + 1], N[i, 0, 2]), (L[j + 1], N[i + 1, 0, 2]), (L[j], N[i + 1, 0, 2])] for i in range(k - 1) for j in range(m)]
    F += [tuple((k - 1) * m + j for j in range(m)), tuple(range(m))[::-1]]; UV += [[(x + 12, y) for x, y, _ in N[-1]], [(-x + 24, y) for x, y, _ in N[0][::-1]]]; p = p + Piece().ajoute(V, F, UV, "jante_argent")
    # patte arriere, inclinee de 20 deg, coins arrondis
    s, c = math.sin(20 * RAD), math.cos(20 * RAD); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = (0, 1, 0), (s, 0, c), (c, 0, -s), (3.72, 0, 2.00); M[:3, 0] = np.cross(M[:3, 1], M[:3, 2]); w = .545; q = bloc(adouci([(-w, -.62), (w, -.62), (w, .353), (-w, .353)], [.01, .01, .17, .17], 45), -.07, .07, .012, "jante_argent", bas=.012)
    return (p + q.T(M)).T(M_NAV), M_NAV @ M


def nav_cartes():
    C = [(-.83, -.03), (.83, -.03), (.83, .93), (.79, 1.18), (.69, 1.42), (.52, 1.66), (-.52, 1.66), (-.69, 1.42), (-.79, 1.18), (-.83, .93)]; p = extrusion(C, .0, EP_C, fin="pcb_noir").T(M_INC) + boite((1.44, 3.58), (-.545, .545), (H_DES - .03, H_DES + EP_C), "pcb_noir") + boite((.13, .84), (-.225, .225), (.0, .17), "pcb_noir")
    for y in (-.05, .05): p = p + boite((.80, .96), (y - .038, y + .038), (.16, .235), "composite_blanc")      # petites broches de la carte avant
    for x, y in ((1.57, .43), (1.57, -.43), (3.12, .43), (3.12, -.43)): p = p + revolution([(H_DES + .03, .055), (H_DES + .12, .055), (H_DES + .12, 0)], 6, "visserie").T(tra(x, y, 0))
    for s, z in PLOTS: p = p + disque(.062, 6, "visserie", EP_C + .012).T(M_INC @ tra(z * M_INC[1, 0], s, 0))
    return p.T(M_NAV)


def nav_diodes():
    d = diode(); p = somme([d.T(M) for M in reperes_diodes("position") + reperes_diodes("eclat")]); c = .052
    for M in reperes_diodes("reconnaissance"): p = p + boite((-c, c), (-c, c), (-.01, .035), "cuivre").T(M)
    return garde(p)


def nav_vis(M_PATTE): return garde(T.seme(tete(.279, "visserie", .012, 10), [M_NAV @ tra(.63, s * .485, H_SOC) @ rot("Z", 35 * s) for s in (-1, 1)] + [M_PATTE @ tra(0, .06, -.07) @ rot("Y", 180)]))
def gaine_nav(): return balaye([(M_NAV @ np.array([*q, 1.0]))[:3] for q in ((3.30, 0, 1.10), (3.62, 0, 1.12), (3.76, 0, .92), (3.80, 0, .55), (3.80, 0, -.02))], .12, 7, "gaine_noire", bouts=False)
def lumiere_nav(genre, r, n, fin, z): return garde(somme([pastille(r, n, fin, z).T(M) for M in reperes_diodes(genre)]))


# ================================================================== 9. MECHES, NERVURE DE FERMETURE
L_MECHE = 165 * MM; Q_MECHE = (float(q_sommet(1.0)) - .72, 253.0)      # le long du bord de fuite [M] : meche du haut a .5 in du coin sur N2PD, .64 sur F-HAHF, 1,0 sur F-HEGM ; meche basse levee dans F-HAHF (EB237651, camera calee)


def selle(q0, dq, av, e, fin):
    """socle d'une meche : enveloppe le bord de fuite sur la hauteur dq (liste d'ecarts) et l'avancee av (une par section)"""
    R = []
    for d, w in zip(dq, av):
        q = np.full(1, q0 + d); su, sl = (float(x[0]) for x in S._long(q)); f = lambda v, h: pt(q, np.array([v]), h)[0]; A, B = f(-su, 0.0), f(sl, 0.0); r = A - f(-su + .3, 0.0); r = r / np.linalg.norm(r) * .075
        R.append([f(-su + w, .002), f(-su + w - .03, e), f(-su + .02, e), A + r + (A - B) * .12, B + r + (B - A) * .12, f(sl - .02, e), f(sl - w + .03, e), f(sl - w, .002)])
    R = np.array(R); c = R.mean((0, 1)); m = R.mean(1, keepdims=True); p = nappe(R, fin, (R - m)[:-1, :-1] + (R - m)[1:, 1:])
    for i, s in ((0, -1), (len(R) - 1, 1)):
        P = R[i]; n = (R[-1] - R[0]).mean(0) * s; g = [(0, 1, 6, 7), (1, 2, 5, 6), (2, 3, 4, 5)]; g = [t if np.cross(P[t[1]] - P[t[0]], P[t[2]] - P[t[0]]) @ n > 0 else t[::-1] for t in g]; p = p + Piece().ajoute(P, g, [[(40 * s + P[k][2], P[k][1] + P[k][0]) for k in t] for t in g], fin)
    return garde(p)


def dir_meche(q0): return np.array([.03, -.07, -1.0]) / np.linalg.norm([.03, -.07, -1.0])      # vers l'arriere, a peine tombante [M] 0 a 10 deg selon les avions
def pied_meche(q0): q = np.full(1, q0); su, sl = S._long(q); return (pt(q, -su)[0] + pt(q, sl)[0]) / 2


def meches():
    P = [(0, 0), (0, .115), (.34, .105), (.34, .082), (1.55, .072), (1.62, .040), (L_MECHE - .80, .034), (L_MECHE - .80, .046), (L_MECHE - .30, .046), (L_MECHE - .30, .036), (L_MECHE, .030), (L_MECHE, 0)]; f = ["gaine_noire"] * 5 + ["meche_noire"] * 1 + ["jaune_vif"] * 3 + ["meche_noire"] * 2
    return somme([revolution(P, 7, fins=f).T(repere(pied_meche(q) + .05 * dir_meche(q), dir_meche(q))) for q in Q_MECHE])


def vis_meches():
    R = []
    for q0, dq, av in ((Q_MECHE[0], .42, .52), (Q_MECHE[1], .46, .42)):
        for s in (-1, 1):
            q = q0 + s * dq; su, sl = S._long(np.array([q])); R += [T.reperes(BOUT, np.array([[-q, float(sl[0]) - av]]), .040)[0]]
    return garde(T.seme(tete(.17, "vis_peinte", .012, 8), R))


def y_peau(x, a, face):
    """hauteur de la peau du bout d'aile, dessus ("h") ou dessous ("b"), a l'aplomb du point (x, a)"""
    w = lin(1.0, 34, 700) * (-1 if face == "h" else 1); q = np.full(len(w), float(x))
    for _ in range(6): X = pt(q, w); q = q + (x - X[:, 0])
    i = np.argsort(X[:, 2]); return float(np.interp(a, X[i, 2], X[i, 1]))


def nervure():
    """nervure blanche au plan du joint, du longeron arriere au bord de fuite ; echancrure bordee par ou passent le guignol de l'aileron et la tresse, et derriere elle un logement ferme qui contient sans les toucher le bras de charniere, le guignol et la bielle poussante du module gauchissement (encombrements mesures, aileron de -20 a +15 deg)"""
    a = np.r_[lin(G.LONGERON_AR(240.0) - .15, -162.8, 4), lin(-162.8, -167.8, 5)[1:], lin(-167.8, -175.6, 6)[1:], -176.6, -177.60]; xh, xb = G.x_bout("saumon", a, "h"), G.x_bout("saumon", a, "b"); yh, yb = G.y_haut(xh, a), G.y_bas(xb, a); of = np.minimum(np.where((a < -171.0) & (a > -175.0), .046, .022), .18 * (yh - yb)); yh, yb = yh - of, yb + np.where(a > -161.2, .085, of); O, n = G.plan_bout("saumon"); n = np.asarray(n, float) / np.linalg.norm(n); O = np.asarray(O, float); e = .032      # le voile touche presque la tranche de la peau (.03) et monte sous sa face : plus de jour entre eux, meme en vue rasante
    X = np.cross(n, [0, 1.0, 0]); X /= np.linalg.norm(X); Y = np.cross(n, X); Y = Y if Y[1] > 0 else -Y; X = np.cross(Y, n); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = X, Y, n, O + e * n; I = np.linalg.inv(M); loc = lambda x, y, aa: (np.stack([x, y, aa, np.ones(np.shape(aa))], -1) @ I.T)[..., :2]
    H, B = loc(G.x_plan("saumon", yh, a), yh, a), loc(G.x_plan("saumon", yb, a), yb, a); fb = lambda x: float(np.interp(x, B[:, 0], B[:, 1])); fh = lambda x: float(np.interp(x, H[:, 0], H[:, 1])); X0, X1, YN = -5.15, -.04, 10.56
    def u(g, r):                                       # echancrure elargie de g : du bas arriere au bas avant
        x0, x1, y = X0 - g, X1 + g, YN + g; t = np.radians([0, 30, 60, 90]); return [(x1, fb(x1))] + [(x1 - r + r * math.cos(k), y - r + r * math.sin(k)) for k in t] + [(x0 + r - r * math.sin(k), y - r + r * math.cos(k)) for k in t] + [(x0, fb(x0))]
    xs = -7.40; H = np.concatenate([[(H[0, 0], 11.78), (xs, 11.78), (xs, fh(xs))], H[H[:, 0] > xs + .05]]); C = [tuple(x) for x in np.concatenate([H, B[B[:, 0] > X1 + .05][::-1], u(0, .22), B[B[:, 0] < X0 - .05][::-1]])]      # coin avant haut degage : la semelle du longeron y aboutit
    p = extrusion(C, 0, .05, [], "aile_int_blanc") + extrusion(u(.17, .32) + u(.012, .225)[::-1], -.034, -.002, [], "aile_int_blanc")
    def fond(x, z):                                    # ordonnee locale juste au-dessus de la face interieure de la peau d'intrados
        y = 8.4
        for _ in range(3): P = O + x * X + y * Y + (z + e) * n; y += float(np.ravel(G.y_bas(P[0], np.array([P[2]])))[0]) + .055 - P[1]
        return y
    xl = lin(-.02, -8.28, 7); haut = [(-8.28, 11.12), (-5.5, 11.12), (-3.2, 10.72), (-.02, 10.72)]; V, F, U = [], [], []; k = len(xl) + len(haut)
    for z in (.045, 2.02): V += [(x, fond(x, z), z) for x in xl] + [(x, y, z) for x, y in haut]
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.array(V[:k] + V[:1])[:, :2], axis=0), axis=1))]
    for j in range(k):
        i = (j + 1) % k
        if j != len(xl) - 1: F.append((j, i, k + i, k + j)); U.append([(L[j], 0), (L[j + 1], 0), (L[j + 1], 2), (L[j], 2)])      # l'avant reste ouvert : bielle et pied du bras y passent
    F.append(tuple(k + j for j in range(k))); U.append([(30 + V[j][0], V[j][1]) for j in range(k)]); q = Piece().ajoute(np.array(V, float), F, U, "aile_int_blanc"); c = np.array(V).mean(0); q = tourne(q, c)
    # voile noir devant le renvoi, prolonge d'un seul tenant sous la peau du dessus et sur celle du dessous jusqu'au logement : il bouche la vue vers l'avant et couvre le dos de la peau (points releves sur la peau, z .13, 2 et 3.1 ; ecart .06 in)
    U0 = [(-8.35, 8.31, 8.40, 8.47), (-9.5, 8.31, 8.41, 8.49), (-11, 8.32, 8.44, 8.53), (-13, 8.36, 8.50, 8.58), (-15, 8.42, 8.59, 8.64), (-16.9, 8.50, 8.69, 8.71), (-16.35, 13.87, 13.78, 13.76), (-15, 13.72, 13.64, 13.62), (-13, 13.45, 13.41, 13.40), (-11, 13.16, 13.15, 13.15), (-9.5, 12.93, 12.93, 12.95), (-8.35, 12.74, 12.76, 12.77)]
    def cale(x, y, z):                                 # .09 in (2,3 mm) en dedans de la peau, quelle que soit sa forme
        s = 1 if y < 11 else -1
        for _ in range(4): P = M @ np.array([x, y, z, 1.0]); y += (y_peau(P[0], P[2], "b" if s > 0 else "h") + .09 * s - P[1]) / max(float(M[1, 1]), .5)
        return (x, y, z)
    r = nappe(np.array([[cale(x, y, z) for y, z in zip(Y_, (.13, 2.0, 3.1))] for x, *Y_ in U0]), NOIR, dec=40); return garde((p + q + tourne(r, np.array([-12.0, 11.0, 1.6]))).T(M))


def tourne(p, c):
    """faces tournees vers le point c (interieur d'un logement)"""
    for i, f in enumerate(p.f):
        P = p.v[list(f)]; Q = np.roll(P, -1, 0)
        if np.cross(P, Q).sum(0) @ (np.asarray(c, float) - P.mean(0)) < 0: p.f[i] = f[::-1]; p.uv[i] = p.uv[i][::-1]
    return p


# ================================================================== 10. MARQUAGES, TRAITS PEINTS, FEUX
def pose_logo(q, v, l, h, pente, face):
    """point de la peau, normale sortante et sens de lecture d'un marquage ; pente en degres au-dessus de l'horizontale, vers l'arriere ; face "e" exterieure (v > 0), "i" interieure (v < 0)"""
    P = pt(np.array([q]), np.array([v]))[0]; n = nm(np.array([q]), np.array([v]))[0]; r = np.array([0, 0, -1.0]) if face == "e" else np.array([0, 0, 1.0]); u = np.array([0, 1.0, 0]); s = math.cos(pente * RAD) * r + (math.sin(pente * RAD) if face == "e" else -math.sin(pente * RAD)) * u; s = s - (s @ n) * n; return P, n, s / np.linalg.norm(s)


_KM = 9.864 / 9.264      # marge transparente de .30 hauteur de lettre autour des images (dessins_aile_saumon.py)
LOGOS = dict(ext=(261.48, 3.75, 9.35 * _KM, 43.5, "e"), int=(261.19, -4.29, 9.42 * _KM, 44.5, "i"))      # centre (q, v) de la toile du mot TBM, longueur de la toile, pente a donner pour 42,8 degres vus de cote [M] F-HAHF vu de gauche, N961PG vu de droite : vues de cote, les deux faces portent leur marquage au meme endroit, centre (a -174,56 ; y 18,87) ; ecart restant aux deux photos .20 a .25 in
def _decors():
    """TBM noir, et 960 rouge dessous, sous la fin du mot. Les deux toiles ont le meme centre et des marges inegales (dessins_aile_saumon.py) : sur l'aile droite, ou l'image est retournee pour rester lisible, mot et nombre tombent encore a la place mesuree"""
    D = []
    for cle, (q, v, l, pente, face) in LOGOS.items():
        P, n, s = pose_logo(q, v, l, l * H_TBM, pente, face); h = np.cross(n, s); lib = "extérieure" if face == "e" else "intérieure"; r = "[M] F-HAHF, N961PG"
        D.append(dict(nom="logo_winglet_" + cle, sur="SAUMON_WINGLET", o=tuple(P), n=tuple(n), x=tuple(s), l=l, h=l * H_TBM, rentre=.28, pas=(.30, .55), image="logo_winglet_tbm", libelle="Marquage TBM de la face %s du winglet" % lib, ref=r))
        D.append(dict(nom="logo_winglet_%s_960" % cle, sur="SAUMON_WINGLET", o=tuple(P + DX_960 * l * s - DY_960 * l * h), n=tuple(n), x=tuple(s), l=l * L_960, h=l * H_960, rentre=.28, pas=(.30, .55), image="logo_winglet_960", libelle="Marquage 960 de la face %s du winglet" % lib, ref=r))
    return D


H_TBM, L_960, H_960, DX_960, DY_960 = 1.64 / 9.864, 10.88 / 9.864, 1.64 / 9.864, 0.0, .1310 / _KM      # fractions de la longueur de la toile du mot TBM, comme dans dessins_aile_saumon.py ; lettres de 25 mm, 31 mm d'une ligne a l'autre [M]
DECORS = _decors()


def tole_winglet(w):
    """bande rapportee du bord d'attaque du winglet : son joint, 20 mm derriere le nez, sur les deux faces ; il part du joint de la glace et suit la maille de la peau w"""
    L = []
    for s in (-1, 1): v = s * .79; d = JO[np.argsort(JO[:, 1])]; q0 = float(np.interp(v + np.linspace(-.14, .14, 15), d[:, 1], d[:, 0]).max()) + .045; q = np.r_[np.arange(q0, 250.4, .26), lin(250.5, 264.6, 15)]; L.append((uvq(np.stack([q, np.full(len(q), v)], 1)), "joint_tole", False))
    return RB.pose("TOLE_WINGLET", RB.faces_carte(w), Carte(True), L, leve=.004)


def deplie_winglet(o):
    """UV du winglet refaites en trois ilots a l'echelle vraie : dessus et dessous vus a plat (le bord d'attaque avance de 3 a 4 in par pouce d'envergure dans le coude : la carte (q, v) y etirait la peinture trois a sept fois), et le nez deroule
    autour de sa propre ligne. A faire apres les bandes, qui lisent encore la carte."""
    me = o.data; n = len(me.loops); U = np.zeros(2 * n, np.float32); me.uv_layers[0].data.foreach_get("uv", U); U = U.reshape(-1, 2).astype(float); st, tt = np.zeros(len(me.polygons), int), np.zeros(len(me.polygons), int); me.polygons.foreach_get("loop_start", st); me.polygons.foreach_get("loop_total", tt); f = np.repeat(np.arange(len(st)), tt)
    peau = np.maximum.reduceat(np.abs(U).max(1), st) < 1000; m = np.stack([np.add.reduceat(U[:, i], st) / tt for i in (0, 1)], 1); q, v = -U[:, 0], U[:, 1]; w = RV[5] * kv(-m[:, 0]); zone = np.where(m[:, 1] < -w, 0, np.where(m[:, 1] > w, 1, 2))[f]; g = peau[f]
    gq, gv = np.arange(238.0, 266.9, .1), np.arange(-3.0, 3.001, .02); P = pt(gq[:, None], gv[None]); k0 = len(gv) // 2; E = P[:, k0]; T_ = np.gradient(E, axis=0); T_ /= np.linalg.norm(T_, axis=1, keepdims=True); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(E, axis=0), axis=1))]
    A = L[:, None] + ((P - E[:, None]) * T_[:, None]).sum(2); d = np.diff(P, axis=1); d = d - (d * T_[:, None]).sum(2, keepdims=True) * T_[:, None]; B = np.concatenate([np.zeros((len(gq), 1)), np.cumsum(np.linalg.norm(d, axis=2), 1)], 1); B -= B[:, k0:k0 + 1]
    x, y = np.clip((q - gq[0]) / .1, 0, len(gq) - 1.001), np.clip((v - gv[0]) / .02, 0, len(gv) - 1.001); i, j = x.astype(int), y.astype(int); x, y = x - i, y - j; lit = lambda M: (M[i, j] * (1 - x) + M[i + 1, j] * x) * (1 - y) + (M[i, j + 1] * (1 - x) + M[i + 1, j + 1] * x) * y
    N = np.where(zone[:, None] == 0, np.stack([-q, ba(q) + v], 1), np.where(zone[:, None] == 1, np.stack([-q + 80, v - ba(q)], 1), np.stack([-lit(A) + 200, lit(B)], 1))); U[g] = N[g]; me.uv_layers[0].data.foreach_set("uv", U.astype(np.float32).ravel()); me.update(); return o


def _feux():
    """un feu par lampe, au centre de ses diodes ; nom commun aux deux ailes (l'export ajoute _G ou _D). Feu de position : rouge a gauche, vert a droite, deux entrees de meme nom, chacune sur sa piece"""
    n = M_PHARE[:3, 2]; f = lambda x, y: (M_PHARE @ np.array([*mmf(x, y), .05, 1.0]))[:3]; R = lambda g: np.mean([M[:3, 3] for M in reperes_diodes(g)], 0); N = lambda g: norme(np.mean([M[:3, 2] for M in reperes_diodes(g)], 0))
    return [dict(nom="aile_atterrissage", genre="atterrissage", p=tuple(f(68.6, 41.25)), dir=tuple(n), piece="SAUMON_LUMIERE_PHARE"), dict(nom="aile_roulage", genre="roulage", p=tuple(f(69.2, 41.25)), dir=tuple(n), piece="SAUMON_LUMIERE_ROULAGE"), dict(nom="aile_nav", genre="nav", p=tuple(R("position")), dir=tuple(norme(N("position") + .9 * U_C)), piece="SAUMON_LUMIERE_NAV_ROUGE", cote="g"), dict(nom="aile_nav", genre="nav", p=tuple(R("position")), dir=tuple(norme(N("position") + .9 * U_C)), piece="SAUMON_LUMIERE_NAV_VERTE", cote="d"),
            dict(nom="aile_eclats", genre="eclat", p=tuple(R("eclat")), dir=tuple(N("eclat")), piece="SAUMON_LUMIERE_ECLAT"), dict(nom="aile_reconnaissance", genre="reconnaissance", p=tuple(R("reconnaissance")), dir=tuple(U_C), piece="SAUMON_LUMIERE_RECONNAISSANCE")]


FEUX = _feux()

# ================================================================== 11. LISTE DES PIECES
def pieces():
    R = []; a = lambda **k: R.append(k); pl, jo, tr = cloison(); wi = winglet()
    a(p=tole_winglet(wi), nom="TOLE_WINGLET", os_="AILE", libelle="Joint de la bande rapportée du bord d'attaque du winglet", ref="[M] photos de N961PG et N960AH", eclate=(14, 4, 0), atlas="H", ouvert=1, niv=2)
    a(p=deplie_winglet(wi), nom="SAUMON_WINGLET", os_="AILE", libelle="Winglet en carbone, du joint avec l'aile à son sommet", ref="[M]", eclate=(14, 4, 0), atlas="W", ouvert=1, niv=5)
    a(p=sommet(), nom="SAUMON_SOMMET", os_="AILE", libelle="Chant arrondi du sommet du winglet", ref="[M]", eclate=(14, 4, 0), atlas="W", ouvert=1, niv=5)
    a(p=bord_fuite(), nom="SAUMON_BORD_FUITE", os_="AILE", libelle="Chant du bord de fuite du winglet", ref="[P]", eclate=(14, 4, 0), atlas="W", ouvert=1, niv=5)
    a(p=bord(), nom="SAUMON_BORD", os_="AILE", libelle="Pièce peinte du bord d'attaque, entre le boudin de dégivrage et la glace des feux", ref="[M]", eclate=(0, 0, 9), atlas="W", niv=5)
    a(p=cadre(), nom="SAUMON_CADRE", os_="AILE", libelle="Cadre peint de la glace des feux", ref="[M]", eclate=(6, 0, 16), atlas="W", ouvert=1, niv=5)
    a(p=glace(), nom="SAUMON_GLACE", os_="AILE", libelle="Glace moulée des feux, fenêtre en forme de cacahuète", ref="[M]", eclate=(6, 0, 22), atlas="V", ouvert=1, niv=5)
    a(p=fonds_joints(), nom="SAUMON_JOINTS", os_="AILE", libelle="Fond noir des joints autour du bout d'aile", ref="[P]", eclate=(3, 0, 4), atlas="X", densite=.5, ouvert=1, niv=2)
    a(p=compartiment(), nom="SAUMON_COMPARTIMENT", os_="AILE", libelle="Compartiment noir des feux", ref="[P] [E]", eclate=(3, 0, 2), atlas="X", densite=.4, ouvert=1, niv=3)
    a(p=pl, nom="SAUMON_CLOISON", os_="AILE", libelle="Cloison courbe entre le phare et le feu de position", ref="[M]", eclate=(3, 0, 6), atlas="X", niv=2)
    a(p=jo, nom="SAUMON_CLOISON_JONC", os_="AILE", libelle="Jonc de caoutchouc sur la tranche de la cloison", ref="[P]", eclate=(3, 0, 6), atlas="X", niv=2)
    a(p=tr, nom="SAUMON_CLOISON_TROUS", os_="AILE", libelle="Perforations de la cloison", ref="[P]", eclate=(3, 0, 6), atlas="X", niv=1, ouvert=1)
    a(p=T.seme(coupelle(), pose(VIS_BORD + VIS_GLACE)), nom="SAUMON_VIS_COUPELLES", os_="AILE", libelle="Vis à coupelle de la pièce de bord d'attaque et du cadre de la glace", ref="[M]", eclate=(3, 0, 20), atlas="X", densite=1.3, ouvert=1, niv=1)
    a(p=vis_joint(), nom="SAUMON_VIS_JOINT", os_="AILE", libelle="Vis à rondelle cuvette le long du joint du winglet", ref="[M] [E] dessous", eclate=(14, 6, 0), atlas="X", ouvert=1, niv=1)
    co, patte = nav_corps(); ph = (0, 0, 14); na = (8, 0, 10)
    a(p=phare_boitier(), nom="SAUMON_PHARE_BOITIER", os_="AILE", libelle="Phare d'atterrissage et de roulage à diodes Whelen 71674, boîtier et cadre", ref="[M] [E] dos", eclate=ph, atlas="X", densite=1.4, ouvert=1, niv=3)
    a(p=phare_optique(), nom="SAUMON_PHARE_LENTILLES", os_="AILE", libelle="Dix-huit lentilles moulées du phare, celles du milieu sous une glace striée", ref="[M]", eclate=ph, atlas="X", densite=1.4, ouvert=1, niv=3)
    a(p=phare_vis(), nom="SAUMON_PHARE_VIS", os_="AILE", libelle="Six vis cruciformes du phare", ref="[M]", eclate=ph, atlas="X", ouvert=1, niv=1)
    a(p=lumiere_phare((0, 1, 4, 5), 1.6, "lumiere_phare", -2.75), nom="SAUMON_LUMIERE_PHARE", os_="AILE", libelle="Diodes du phare d'atterrissage, allumées", ref="[M]", eclate=ph, atlas="L", ouvert=1, niv=5)
    a(p=lumiere_phare((2, 3), 1.4, "lumiere_roulage", -3.1), nom="SAUMON_LUMIERE_ROULAGE", os_="AILE", libelle="Diodes du phare de roulage, allumées", ref="[M]", eclate=ph, atlas="L", ouvert=1, niv=5)
    a(p=co, nom="SAUMON_FEU_CORPS", os_="AILE", libelle="Feu de position et à éclats Whelen 71170 : socle, corps moulé et patte de fixation", ref="[C] plan constructeur", eclate=na, atlas="X", densite=1.3, niv=3)
    a(p=nav_cartes(), nom="SAUMON_FEU_CARTES", os_="AILE", libelle="Circuits imprimés noirs du feu de position et à éclats", ref="[C]", eclate=na, atlas="X", densite=1.2, ouvert=1, niv=3)
    a(p=nav_diodes(), nom="SAUMON_FEU_DIODES", os_="AILE", libelle="Diodes du feu de position et à éclats sur leurs supports", ref="[C] [M]", eclate=na, atlas="X", densite=1.4, ouvert=1, niv=2)
    a(p=nav_vis(patte), nom="SAUMON_FEU_VIS", os_="AILE", libelle="Trois vis de fixation du feu de position", ref="[C]", eclate=na, atlas="X", ouvert=1, niv=1)
    a(p=gaine_nav(), nom="SAUMON_FEU_GAINE", os_="AILE", libelle="Gaine tressée noire du faisceau du feu de position", ref="[C] trajet [E]", eclate=na, atlas="X", densite=.7, ouvert=1, niv=1)
    a(p=lumiere_nav("position", .040, 6, "lumiere_nav_rouge", .080), nom="SAUMON_LUMIERE_NAV_ROUGE", os_="AILE", libelle="Diodes rouges du feu de position gauche, allumées", ref="[C]", eclate=na, atlas="L", ouvert=1, cote="g", niv=5)
    a(p=lumiere_nav("position", .040, 6, "lumiere_nav_verte", .080), nom="SAUMON_LUMIERE_NAV_VERTE", os_="AILE", libelle="Diodes vertes du feu de position droit, allumées", ref="[C]", eclate=na, atlas="L", ouvert=1, cote="d", niv=5)
    a(p=lumiere_nav("eclat", .022, 6, "lumiere_eclat", .080), nom="SAUMON_LUMIERE_ECLAT", os_="AILE", libelle="Diodes du feu à éclats, allumées", ref="[C]", eclate=na, atlas="L", ouvert=1, niv=5)
    a(p=lumiere_nav("reconnaissance", .036, 6, "lumiere_reconnaissance", .042), nom="SAUMON_LUMIERE_RECONNAISSANCE", os_="AILE", libelle="Diodes de reconnaissance au sol, allumées", ref="[C]", eclate=na, atlas="L", ouvert=1, niv=5)
    a(p=selle(Q_MECHE[0], (-.62, -.40, .30, .72), (.62, .84, .86, .70), .042, PEINT), nom="SAUMON_MECHE_SOCLE_HAUT", os_="AILE", libelle="Socle peint de la mèche du sommet, à cheval sur le bord de fuite", ref="[M] [E] épaisseur", eclate=(8, 3, -14), atlas="W", ouvert=1, niv=3)
    a(p=selle(Q_MECHE[1], (-.80, -.50, .50, .80), (.46, .80, .80, .46), .042, PEINT), nom="SAUMON_MECHE_SOCLE_BAS", os_="AILE", libelle="Platine peinte de la mèche basse, à cheval sur le bord de fuite", ref="[M] N960AH : peinte comme le winglet ; [E] épaisseur", eclate=(8, 0, -14), atlas="W", ouvert=1, niv=3)
    a(p=vis_meches(), nom="SAUMON_MECHE_VIS", os_="AILE", libelle="Vis des socles de mèches", ref="[M] [E] place", eclate=(8, 1, -14), atlas="W", ouvert=1, niv=1)
    a(p=meches(), nom="SAUMON_MECHES", os_="AILE", libelle="Mèches d'électricité statique du winglet, 165 mm", ref="[C] [M]", eclate=(8, 1, -20), atlas="X", densite=1.2, niv=3)
    a(p=nervure(), nom="SAUMON_NERVURE", os_="AILE", libelle="Nervure de fermeture du winglet, derrière le longeron ; elle ferme la baie de l'aileron", ref="[M] [E] bordure", eclate=(8, 2, -4), atlas="X", densite=.7, ouvert=1, niv=3)
    return R
