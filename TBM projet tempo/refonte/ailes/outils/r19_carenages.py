# -*- coding: utf-8 -*-
"""carenages de rail : un rang de plus la ou la quille tournait de plus de 8 degres d'un coup (silhouette en ligne brisee a 30 cm) ; les courbes de depart, dans mouv_aile_mecavolet.py, ne changent pas."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fonctions import change
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "atelier"); essai = "essai" in sys.argv
F = R + "/aile/pieces_aile_mecavolet.py"
change(F, apres={"_evase": '''

def _etages(P, ii, seuil=8.0):
    """rangs comptes depuis la bouche : en ajoute un au milieu des intervalles dont un bout tourne de plus de `seuil` degres le long de la coque ; courbe de Hermite par les rangs releves, qui restent en place. Rend aussi les numeros ii mis a jour. Le dernier intervalle, ferme sur une arete ou sur un point, ne change pas"""
    ii = list(ii)
    for _ in range(2):
        n, m = P.shape[:2]; d = np.diff(P, axis=0); h = np.maximum(np.linalg.norm(d[:, m // 2], axis=1), 1e-6); t = d / np.maximum(np.linalg.norm(d, axis=2, keepdims=True), 1e-9); v = np.zeros(n); v[1:-1] = np.degrees(np.arccos(np.clip((t[1:] * t[:-1]).sum(2), -1, 1)))[:, 1:-1].max(1); v[-2] = min(v[-2], seuil)
        T = np.empty_like(P); T[0], T[-1] = d[0] / h[0], d[-1] / h[-1]; T[1:-1] = (d[:-1] * (h[1:] / h[:-1])[:, None, None] + d[1:] * (h[:-1] / h[1:])[:, None, None]) / (h[:-1] + h[1:])[:, None, None]; L, pos = [], []
        for i in range(n):
            pos.append(len(L)); L.append(P[i])
            if i < n - 2 and max(v[i], v[i + 1]) > seuil and h[i] > 14: L.append((P[i] + P[i + 1]) / 2 + (T[i] - T[i + 1]) * h[i] / 8)
        P = np.array(L); ii = [pos[i] for i in ii]
        if len(P) == n: break
    return P, ii
'''}, textes=[
('P = _evase(base, k, mob); n, m = P.shape[:2]; jq = m // 2;', 'P, ii = _etages(_evase(base, k, mob)[::1 if mob else -1], RANGS[k if mob else "fixe"]); P = P if mob else P[::-1]; n, m = P.shape[:2]; jq = m // 2;'),
('    ii = RANGS[k if mob else "fixe"]; iw = ii[-1];', '    iw = ii[-1];'),
], essai=essai)
