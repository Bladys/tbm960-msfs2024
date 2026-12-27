# -*- coding: utf-8 -*-
"""Bout de l'aile gauche du TBM 960, module « saumon » : winglet, piece peinte du bord d'attaque, glace des feux et son cadre, compartiment noir, bloc phare et roulage (Whelen 71674),
bloc navigation, eclats et reconnaissance (Whelen 71170), meches d'electricite statique, nervure de fermeture. Tout est decrit a gauche (x > 0), au repos ; groupe AILE (fixe).

Peau : surface commune PEAU, sauf le bord d'attaque (tableau NEZ, places 232 au sommet) et le bord de fuite (tableau ARR, places 246 au sommet), recales sur des photos ; l'ecart s'annule avant la limite avec le module peau. La silhouette de face est celle de la surface commune, sauf le dessous du coude (tableau COUDE) : descendu de 6 a 8 mm pour rejoindre la silhouette mesuree. Si surface_aile.py recoit un jour ces corrections, vider ces trois tableaux.
Places (q, v) : q = position en envergure (= x sur l'aile), v = longueur le long de la section depuis le bord d'attaque, negative dessus / dedans, positive dessous / dehors."""
import math
import numpy as np
import cotes_aile as G
import surface_aile as S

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
_AV = S.pchip(NEZ[:, 0], NEZ[:, 1]); _BA0 = S.BA; _AR = S.pchip(ARR[:, 0], ARR[:, 1]); _BF0 = S.BF


# Dessous du coude : le ventre et le bord de fuite descendent un peu plus que la surface commune, de 6 a 7 mm sur la silhouette de face mesuree (SILHOUETTE_EXT) et de .3 a .6 in sur F-HEGM et F-HAHF.
# Depart nul a la limite avec l'aileron et la peau (240) : la correction est donc partielle vers 240-242.
COUDE = np.array([(240.0, 0), (241, .08), (242, .22), (243, .32), (244, .34), (245, .27), (246, .18), (247, .10), (248.5, .03), (250, 0)])      # q, descente (in) du bord de fuite, perpendiculaire au chemin vu de face [M] ; partage dans la section [E]
_CO = S.pchip(COUDE[:, 0], COUDE[:, 1])
def _coude(q): q = np.asarray(q, float); return np.where((q > COUDE[0, 0]) & (q < COUDE[-1, 0]), _CO(np.clip(q, COUDE[0, 0], COUDE[-1, 0])), 0.0)


def _av(q): q = np.asarray(q, float); return np.where((q > NEZ[0, 0]) & (q < NEZ[-1, 0]), _AV(np.clip(q, NEZ[0, 0], NEZ[-1, 0])), 0.0)
def ba(q): return _BA0(q) + _av(q)      # bras axial du bord d'attaque corrige
def _ar(q): q = np.asarray(q, float); return np.where((q > ARR[0, 0]) & (q < ARR[-1, 0]), _AR(np.clip(q, ARR[0, 0], ARR[-1, 0])), 0.0)
def bf(q): return _BF0(q) + _ar(q)      # et du bord de fuite


_LQ = np.array([230.7, 231.96, 235.72, 236.98, 237.8, 238.8, 240.5, 242, 246, 250, 253, 256, 262]); _LS = np.array([6.6, 6.9, 7.5, 7.6, 7.7, 10, 13, 16, 14, 12, 16, 40, 60])      # longueur (in) derriere le bord d'attaque commun ou la correction a disparu (avant la limite avec la peau)


def brut(q, tau):
    """point de la peau du bout d'aile ; tau comme surface_aile.brut (-1 bord de fuite dessus, 0 bord d'attaque, +1 bord de fuite dessous)"""
    q, tau = np.broadcast_arrays(np.asarray(q, float), np.asarray(tau, float)); P = _plan(q, tau); d = _coude(q) * S.lisse(np.abs(tau), .30, .92)
    if np.any(d > 1e-9): an = S._k(S._AN, q); P = P + np.stack([d * np.sin(an), -d * np.cos(an), 0 * d], -1)
    return P


def _plan(q, tau):
    """surface commune, bords d'attaque et de fuite recales dans le plan de la section"""
    P0 = S.brut(q, tau)
    if not np.any(np.abs(_av(q)) + np.abs(_ar(q)) > 1e-9): return P0
    try: S.BA = ba; P1 = S.brut(q, tau); S.BA = _BA0; S.BF = bf; P2 = S.brut(q, tau)
    finally: S.BA, S.BF = _BA0, _BF0
    return P2 + (P1 - P0) * (1 - S.lisse((_BA0(q) - P0[..., 2]) / np.interp(q, _LQ, _LS), .3, 1.0))[..., None]


def normale_brute(q, tau, dq=.02, dt=.0008):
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
