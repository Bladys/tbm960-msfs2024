# -*- coding: utf-8 -*-
"""Partie souple du flexible de frein du train principal : du collier bleu clair du fut (fixe) a travers l'anneau blanc du compas superieur, boucle libre en S, jusqu'au collier P du bloc dore de l'axe bas (qui suit la fourche).
Longueur constante ; le flexible coulisse dans l'anneau. Poses donnees train SORTI, par rapport au groupe JAMBE au repos. numpy seul.
La boucle : forme d'equilibre d'un tuyau de 12,0 in (flexion la plus faible, rayon d'au moins 1,3 in, bouts pinces, libre dans l'anneau, a cote du fut, des compas et de la bielle de porte), calculee une fois pour toutes tous les 10 % de course. Elle passe a 1,8 px (.08 in) de la boucle de la photo Daher b, amortisseur a .67 ; cette photo est prise de l'avant : le ventre du flexible part vers l'exterieur autant que vers l'avant.
Sur la photo Daher e le collier du fut est 1,3 in plus haut et la boucle remonte derriere le pied du compas : un autre montage, non repris.
Flexible hydraulique du verin : du coude de la valve selectrice, qui bascule avec le corps du verin, au tuyau fixe derriere la poche."""
from math import comb
import numpy as np
import cotes_aile as G

BASE = np.array([G.X_JAMBE, G.Y_BAS_FUT, G.A_JAMBE])                                   # repere jambe : u vers l'exterieur, h au-dessus du bas du fut, d devant l'axe du fut
N_OS = 24
DEPART, T_DEPART = np.array([1.50, 2.46, 3.95]), np.array([-.05, -.80, .60])            # sortie du collier bleu clair [P] photo Daher b
GUIDE, AXE_GUIDE = np.array([2.10, 2.995, .872]), np.array([.172, .983, -.062])          # centre et axe de l'anneau blanc, repere du compas superieur : (u, distance a l'axe haut le long du bras, vers l'avant) [M] contour de l'anneau cale sur la photo Daher b a .5 px pres
R_GUIDE, L_GUIDE = (.65, .737), .604                                                     # rayons et longueur de l'anneau [M] idem

PINCE, T_PINCE = np.array([3.52, G.COMPAS_B0[1] - G.Y_BAS_FUT + .19, 3.67]), np.array([.04, -.968, -.239])      # collier P du bas, amortisseur detendu [M] photo Daher b
LONGUEUR = 12.0                                                                          # [M] photo Daher b ; amortisseur detendu, la corde collier-anneau-collier fait deja 11,65 in
H0 = G.COMPAS_H0 - BASE; B0 = G.COMPAS_B0 - BASE
_u = lambda v: np.asarray(v, float) / np.linalg.norm(v)
# enfoncement 0, .1 ... 1 : onze noeuds (u, h, d) tous les pouces le long du flexible, entre les deux colliers
TABLE = np.array([
    [1.481, 1.617, 4.483, 1.566, 0.676, 4.802, 1.762, -0.296, 4.909, 2.044, -1.255, 4.898, 2.374, -2.198, 4.883, 2.708, -3.14, 4.858, 3.008, -4.091, 4.79, 3.242, -5.054, 4.659, 3.393, -6.021, 4.459, 3.467, -6.984, 4.204, 3.493, -7.945, 3.927],
    [1.487, 1.641, 4.521, 1.59, 0.766, 4.991, 1.807, -0.143, 5.344, 2.112, -1.055, 5.617, 2.467, -1.961, 5.845, 2.827, -2.887, 5.945, 3.142, -3.826, 5.835, 3.371, -4.741, 5.508, 3.492, -5.607, 5.026, 3.522, -6.447, 4.486, 3.508, -7.317, 3.995],
    [1.494, 1.659, 4.547, 1.61, 0.84, 5.107, 1.838, -0.003, 5.591, 2.148, -0.858, 6.005, 2.51, -1.717, 6.365, 2.882, -2.625, 6.542, 3.21, -3.556, 6.416, 3.445, -4.423, 5.987, 3.557, -5.19, 5.357, 3.563, -5.907, 4.662, 3.52, -6.689, 4.043],
    [1.506, 1.675, 4.567, 1.652, 0.909, 5.192, 1.897, 0.133, 5.771, 2.207, -0.658, 6.298, 2.558, -1.466, 6.769, 2.91, -2.366, 7.004, 3.223, -3.297, 6.857, 3.453, -4.12, 6.349, 3.568, -4.788, 5.617, 3.576, -5.38, 4.813, 3.527, -6.063, 4.088],
    [1.527, 1.693, 4.587, 1.711, 0.986, 5.268, 1.969, 0.28, 5.927, 2.25, -0.45, 6.55, 2.545, -1.222, 7.109, 2.826, -2.132, 7.386, 3.089, -3.073, 7.216, 3.316, -3.852, 6.643, 3.47, -4.415, 5.835, 3.53, -4.872, 4.949, 3.518, -5.442, 4.132],
    [1.536, 1.706, 4.6, 1.741, 1.047, 5.323, 2.013, 0.411, 6.044, 2.303, -0.228, 6.756, 2.598, -0.936, 7.392, 2.859, -1.844, 7.686, 3.09, -2.779, 7.462, 3.3, -3.501, 6.815, 3.454, -3.968, 5.948, 3.522, -4.315, 5.013, 3.517, -4.804, 4.147],
    [1.541, 1.722, 4.616, 1.755, 1.117, 5.382, 2.03, 0.554, 6.16, 2.326, -0.006, 6.933, 2.635, -0.655, 7.622, 2.912, -1.552, 7.925, 3.15, -2.468, 7.649, 3.356, -3.121, 6.932, 3.497, -3.484, 6.015, 3.548, -3.729, 5.047, 3.523, -4.159, 4.153],
    [1.535, 1.741, 4.636, 1.73, 1.192, 5.447, 2.005, 0.705, 6.275, 2.358, 0.237, 7.084, 2.817, -0.309, 7.777, 3.306, -1.12, 8.046, 3.69, -1.957, 7.701, 3.894, -2.538, 6.924, 3.909, -2.854, 5.979, 3.773, -3.077, 5.015, 3.579, -3.505, 4.141],
    [1.525, 1.76, 4.654, 1.695, 1.266, 5.504, 1.972, 0.858, 6.374, 2.412, 0.506, 7.196, 3.082, 0.122, 7.819, 3.851, -0.477, 7.944, 4.407, -1.133, 7.466, 4.583, -1.646, 6.636, 4.42, -2.008, 5.723, 4.047, -2.332, 4.855, 3.648, -2.839, 4.099],
    [1.51, 1.771, 4.664, 1.658, 1.319, 5.541, 1.947, 0.995, 6.44, 2.463, 0.772, 7.26, 3.271, 0.569, 7.793, 4.185, 0.214, 7.76, 4.804, -0.246, 7.149, 4.935, -0.698, 6.278, 4.662, -1.121, 5.42, 4.17, -1.565, 4.673, 3.683, -2.17, 4.051],
    [1.496, 1.777, 4.67, 1.621, 1.365, 5.569, 1.913, 1.128, 6.492, 2.465, 1.024, 7.312, 3.324, 0.97, 7.794, 4.283, 0.802, 7.675, 4.916, 0.494, 6.989, 5.021, 0.105, 6.086, 4.705, -0.331, 5.249, 4.184, -0.835, 4.564, 3.687, -1.505, 4.019]], float).reshape(11, 11, 3)
_R = np.linalg.inv(4 * np.eye(11) + np.eye(11, k=1) + np.eye(11, k=-1))                   # courbe lisse par les noeuds, pentes imposees aux deux bouts
_t = np.linspace(0, 1, 91)[:, None]; _BZ = np.hstack([comb(5, k) * _t ** k * (1 - _t) ** (5 - k) for k in range(6)])


def anneau(v):
    """centre et axe de l'anneau blanc pour un enfoncement v"""
    S = G._coude(H0, B0 + np.array([0, G.COURSE_AMORTI * v, 0]), G.L_COMPAS, (0, 0, 1)); x = np.array([1.0, 0, 0]); s = _u(S - H0); w = np.cross(x, s); w = w if w[2] > 0 or w[1] > 0 else -w
    return H0 + GUIDE[0] * x + GUIDE[1] * s + GUIDE[2] * w, _u(AXE_GUIDE[0] * x + AXE_GUIDE[1] * s + AXE_GUIDE[2] * w)


def _lg(P): return float(np.linalg.norm(np.diff(P, axis=0), axis=1).sum())


def _regle(v):
    """valeurs de la table pour un enfoncement v (cubique passant par les lignes, sans cassure)"""
    x = min(max(float(v), 0.0), 1.0) * 10; i = min(int(x), 9); f = x - i; T = TABLE; p1, p2 = T[i], T[i + 1]; p0 = T[i - 1] if i else 2 * p1 - p2; p3 = T[i + 2] if i < 9 else 2 * p2 - p1
    return p1 + .5 * f * (p2 - p0 + f * (2 * p0 - 5 * p1 + 4 * p2 - p3 + f * (3 * (p1 - p2) + p3 - p0)))


def courbe(v, m=10):
    """trajet complet, du collier du fut au collier P, m points par pouce"""
    P = np.vstack([DEPART, _regle(v), PINCE + np.array([0, G.COURSE_AMORTI * v, 0])]); a, b = _u(T_DEPART), _u(T_PINCE); D = 3 * (P[2:] - P[:-2]); D[0] -= a; D[-1] -= b; D = np.vstack([a, _R @ D, b]); t = np.linspace(0, 1, m, endpoint=False)[None, :, None]
    p, q, d, e = P[:-1, None], P[1:, None], D[:-1, None], D[1:, None]; return np.vstack([((2 * t ** 3 - 3 * t ** 2 + 1) * p + (t ** 3 - 2 * t ** 2 + t) * d + (3 * t ** 2 - 2 * t ** 3) * q + (t ** 3 - t ** 2) * e).reshape(-1, 3), P[-1:]])


def _reperes(P, n, x):
    """n reperes regulierement espaces le long d'une ligne, sans vrille depuis la direction x ; Z suit la ligne"""
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; s = np.linspace(0, L[-1], n); O = np.stack([np.interp(s, L, P[:, i]) for i in range(3)], 1)
    e = .06; T = np.stack([np.interp(np.minimum(s + e, L[-1]), L, P[:, i]) - np.interp(np.maximum(s - e, 0), L, P[:, i]) for i in range(3)], 1); T /= np.linalg.norm(T, axis=1)[:, None]
    x = np.array(x, float); R = []
    for o, t in zip(O, T):
        x = _u(x - (x @ t) * t); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = x, np.cross(t, x), t, o; R.append(M)
    return np.array(R)


def poses(v):
    """N_OS reperes le long du flexible de frein"""
    return _reperes(courbe(float(v)) + BASE, N_OS, (1, 0, 0))


# ------------------------------------------------------------------ flexible hydraulique du verin de train (positions absolues : il va d'une piece mobile a une piece fixe)
_VF, _VT = np.asarray(G.VERIN_FIXE, float), np.asarray(G.VERIN_TIGE0, float); _vz = _u(_VT - _VF); _vx = _u(np.array([0, 1.0, 0]) - _vz[1] * _vz); _vy = np.cross(_vz, _vx)      # repere du verin : x vers le haut, y vers l'avant, z le long de l'axe depuis l'oeil fixe
N_OS_V, LONGUEUR_V = 10, 4.68
COUDE_V = _VF + 2.96 * _vx - .44 * _vy + 1.05 * _vz                                      # bout du coude de la valve selectrice
TUYAU_V, T_TUYAU_V = np.array([46.70, -17.10, -165.38]), _u(np.array([-1.0, .22, -.18]))      # bout du tuyau rigide fixe et sa direction [E]


def courbe_v(t):
    """le corps du verin bascule de 9,7 degres pendant le repli et rapproche son coude du tuyau de .44 in : le flexible, de longueur constante, pend alors un peu plus bas"""
    C = G.etat(dict(volet=0, aileron=0, tab=0, train=min(max(float(t), 0.0), 1.0), amorti=0, roue=0))["VERIN_CORPS"]; S = G.applique(C, COUDE_V); ts = G.applique(C, COUDE_V - _vz) - S; F = TUYAU_V; u = _u(F - S); n = np.array([0, -1.0, -.05]); n = _u(n - (n @ u) * u)
    def b(k): return _BZ @ np.array([S, S + 1.15 * ts, S * .62 + F * .38 + n * k, S * .38 + F * .62 + n * k, F - 1.15 * T_TUYAU_V, F])
    lo, hi = 0.0, 3.0
    for _ in range(40):
        k = (lo + hi) / 2
        if _lg(b(k)) > LONGUEUR_V: hi = k
        else: lo = k
    return b((lo + hi) / 2)


def poses_v(t):
    """N_OS_V reperes le long du flexible du verin"""
    return _reperes(courbe_v(t), N_OS_V, (0, 0, 1))


CHAINES = {"FLEXIBLE_FREIN": dict(cle="amorti", parent="JAMBE", repos=poses(0.0), poses=poses), "FLEXIBLE_VERIN": dict(cle="train", repos=poses_v(0.0), poses=poses_v)}

if __name__ == "__main__":
    for v in (0, .05, .2, .35, .5, .64, .8, .95, 1):
        P = courbe(v); d = np.diff(P, axis=0); l = np.linalg.norm(d, axis=1); k = np.linalg.norm(np.diff(d / l[:, None], axis=0), axis=1) / (.5 * (l[1:] + l[:-1])); print(v, "long. %.3f" % _lg(P), "rayon mini %.2f" % (1 / k.max()), "anneau", np.round(anneau(v)[0], 2), "plus en avant", np.round(P[P[:, 2].argmax()], 2), "u %.2f a %.2f" % (P[:, 0].min(), P[:, 0].max()), "h %.2f a %.2f" % (P[:, 1].min(), P[:, 1].max()))
    print("ecart a la longueur, tous les 2 %% : %.3f in" % max(abs(_lg(courbe(v)) - LONGUEUR) for v in np.linspace(0, 1, 51)))
