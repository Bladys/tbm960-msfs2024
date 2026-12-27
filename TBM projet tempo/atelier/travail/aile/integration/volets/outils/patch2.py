# -*- coding: utf-8 -*-
"""carenages (mes fichiers), deuxieme passe"""
import sys; sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/volets/outils"); sys.dont_write_bytecode = True
from patch1 import patch
patch("pieces_aile_mecavolet.py", [
    ('I=[(0, 262.5), (150, 261.5), (225, 265), (300, 271.5), (344, 278.5), (387, 372)]', 'I=[(0, 262.5), (150, 261.5), (225, 265), (300, 271.5), (336, 277.3), (387, 372)]'),
    ('(.80, .955), (.93, .84), (.985, .66), (1.0, .42), (1.0, .2), (1.0, 0)])\n', '''(.80, .955), (.93, .84), (.985, .66), (1.0, .42), (1.0, .2), (1.0, 0)])


def _dense(Q, S):
    """ajoute un point au milieu des segments S, sur la courbe de Catmull-Rom : l'arrondi du fond ne se lit plus en facettes sur la tranche du joint"""
    Q = np.array(Q, float); R = []
    for i in range(len(Q)):
        R.append(Q[i])
        if i in S: R.append((-Q[i - 1] + 9 * Q[i] + 9 * Q[i + 1] - Q[i + 2]) / 16)
    return np.array(R)


SECTION = {k: _dense(SECTION[k], S) for k, S in (("C", (4, 5, 8, 9)), ("I", (4, 5, 9, 10)), ("E", (4, 8, 9, 10)))}
FLANC_E = 7.5                                                                        # [M] F-HAHF : bord haut du flanc exterieur du carenage mobile E, sous la peau du volet (mm) ; la plaque de bout du volet le recouvre et descend plus bas (VOLET._lame)
'''),
    ('tl = bout + (t0 - bout) * f, bout + (t1 - bout) * g;' if False else 'tl, tr = bout + (t0 - bout) * f, bout + (t1 - bout) * g;', 'tl, tr = bout + (t0 - bout) * (np.minimum(1, 1.07 * f) if k == "E" else f), bout + (t1 - bout) * g;'),
    ('- 15 * np.clip(1 - b / .22, 0, 1) ** 2 - 12 * np.clip((b - .8) / .2, 0, 1) ** 2;', '- 15 * np.clip(1 - b / .22, 0, 1) ** 2 - 4.5 * np.clip((b - .86) / .14, 0, 1) ** 2;      # [M] F-HAHF : bout droit, coin du bas de 5 mm de rayon seulement\n       '),
    ('* (se - sh_)' if False else 's); h = hb - .4 - b[None] * (hb - kq)', 's); h = hb - .4 - b[None] * (hb - kq)\n        if k == "I": h -= 1.5 * np.clip((s - 300) / 35, 0, 1) * (1 - b[None]) ** 8      # pres du bord de fuite la levre touchait la peau du volet\n        if k == "E": h[:, -1] -= FLANC_E'),
    ('''        if k == "E" and j: continue
        P[:, j, 2] += sgn * 3.0''', '''        if k == "E" and j or k == "I" and not j: continue      # ni du cote de l'aileron (E), ni du cote du fuselage (I)
        P[:, j, 2] += sgn * 3.0'''),
    ('EXT, INT = "fuselage_ext", "composite_blanc"; ib =', 'EXT, INT = "fuselage_ext", "stratifie_vert"; ib ='),
    ('L = J[-1] * .35 + P[-1] * .65; L[:, 0] += 2.6; p = p + FO.balaye([tuple(v * K) for v in L], 2.7 * K, 5, "joint_noir", True).T(MR[k])', 'L = J[-1] * .8 + P[-1] * .2; L[:, 0] += 2.2; p = p + FO.balaye([tuple(v * K) for v in L], 2.3 * K, 5, "joint_noir", True).T(MR[k])'),
    ('plaque([(-133, y(-133) - 4.8), (-75, y(-75) - 4.8), (-75, y(-75) - .5), (-133, y(-133) - .5)], 21.9, 22.3,', 'plaque([(-114, y(-114) - 4.8), (-56, y(-56) - 4.8), (-56, y(-56) - .5), (-114, y(-114) - .5)], 21.9, 22.3,'),
    ('    VIS = dict(fixe=dict(I=(-171.1, -174.9), C=(-167.0, -171.2), E=()), mobile=dict(I=(-183.0, -189.2), C=(-176.9, -180.6, -187.3), E=(-174.9, -177.6)))[moitie][k]\n', '''    if k == "C" or k == "I" and moitie == "fixe":      # [M] F-HAHF : trait noir de 4 mm au pied des carenages central (les deux moities) et interieur (moitie fixe)
        p = p + somme([_cordon(P, j, sgn) for j, sgn in ((0, -1), (m - 1, 1))]).T(MR[k])
    VIS = dict(fixe=dict(I=(-171.1, -174.55), C=(-167.1, -171.2), E=()), mobile=dict(I=(-183.0, -189.2), C=(-176.8, -180.4, -186.9), E=(-174.9, -177.6)))[moitie][k]
'''),
    ('        for cote in (0, 1):\n            sv = 0.0', '        for cote in (0, 1) if k != "E" else (0,):      # flanc exterieur du carenage E : aucune vis, la plaque de bout du volet le recouvre\n            sv = 0.0'),
    ('X_, Y_ = _surface(P, N, sv, 10.5, cote); plat = k == "E" and cote; p = p + croix(4.4, .95, 1.5, "vis_peinte" if not plat else "vis_noire", 30 * a % 90, 10, .8).T(', 'X_, Y_ = _surface(P, N, sv, 11.5, cote); p = p + (croix(4.4, 1.0, 1.5, "vis_peinte", 30 * a % 90, 10, .8) + rev([(.05, 8.2), (.45, 8.0), (.92, 4.4)], 12, "cadmium_jaune")).T('),
    ('def _surface(P, N, s, prof, cote):', '''def _cordon(P, j, sgn, larg=1.5, haut=3.4):
    """mastic noir entre le bord haut d'un flanc et la peau : une bande, de la peau (a larg mm du bord) au flanc (haut mm plus bas)"""
    a, b = P[:, j], P[:, j + (1 if j == 0 else -1)]; l = np.linalg.norm(b - a, axis=1)[:, None]; H = a + [0, .2, sgn * larg]; B = a + (b - a) / np.maximum(l, 1e-6) * np.minimum(haut, .9 * l) + [0, 0, sgn * .2]; n = len(P); x = np.r_[0, np.cumsum(np.linalg.norm(np.diff(a, axis=0), axis=1))] * K; F, U = [], []
    for i in range(n - 1): F.append((i, i + 1, n + i + 1, n + i)[::-sgn]); U.append([(320 + 20 * sgn + x[q % n], .15 * (q >= n)) for q in F[-1]])
    return Piece().ajoute([tuple(v * K) for v in np.concatenate([H, B])], F, U, "joint_noir")


def _surface(P, N, s, prof, cote):'''),
    ('X_, Y_ = _surface(P, _normales(P), -186.0, 29.0, 1); pose("mv_jacking_point"', 'X_, Y_ = _surface(P, _normales(P), -158.0, 35.0, 1); pose("mv_jacking_point"'),
    ('"[C] N101NX, redessiné", rug=.35)', '"[C] N101NX, redessiné ; place [M] F-HAHF", rug=.35)'),
])
