# -*- coding: utf-8 -*-
import sys; sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/volets/outils"); sys.dont_write_bytecode = True
from patch1 import patch
patch("pieces_aile_volet.py", [
    ('''def plaque_i():
    """plaque de bout interieure : le long du bout de la langue, puis droit devant jusqu'au joint du carenage, bord avant en biais ; une paroi courbe suit en plus le coin de la langue jusqu'au passage du rail"""
''', '''def _trace_i(dec):
    """chemin (s, t) de la plaque de bout interieure, du bord de fuite au joint des carenages : le long du bout de la langue, puis tout droit jusqu'au flanc du carenage mobile (t = -32). [M] T7-LCNH et F-WWRR : elle touche ce flanc devant et s'en ecarte vers l'arriere"""
    C = [(s, VI + dec) for s in _suite(SI + EA + 2, SU.s_bf(VI + dec) - 2, VI + dec)[::-1]] + [(s, t) for s, t, _, _ in coin_i(16, dec)[1:] if s > SI + 50]; return C + [(S_AVANT, T0["I"] - 33.5 + dec - 1.8)]


def dessous_i():
    """peau d'intrados de la langue, entre la plaque de bout interieure et le flanc du carenage mobile (elle repose dessus) : un triangle de 0 mm devant a 36 mm derriere. [M] presence : XO125 vu de dessous, aucune ouverture entre le carenage et le fuselage ; bande a l'ombre qui s'elargit vers l'arriere sur T7-LCNH"""
    C = np.array(_trace_i(3.1))[::-1]; s1 = float(C[-1, 0]); A = []
    for s in list(np.linspace(S_AVANT + 9, 100, 4)) + [120, 142, 170, 205, 240, 285, 330, 375, 415, s1]:
        t0, t1 = float(np.interp(s, C[:, 0], C[:, 1])), T0["I"] - 30.4; b0, b1 = SU.bas(s, t0) + .1, SU.bas(s, t1) + .1; e = min(1.2, .3 * (SU.haut(s, t0) - b0)); A.append([(s, b0, t0), (s, b1, t1), (s, b1 + e, t1), (s, b0 + e, t0)])
    return solide(A, PEINT)


def plaque_i():
    """plaque de bout interieure : le long du bout de la langue, puis droit devant jusqu'au joint du carenage, bord avant en biais ; une paroi courbe suit en plus le coin de la langue jusqu'au passage du rail"""
    if EA > 60:
        D = _trace_i(1.8); q = D[-2]; h = q[0] - 14; n = len(D) - 1; k = [(s, t) for s, t, _, _ in coin_i(16, 1.8)[1:] if s <= SI + 50 and t < T0["I"] - 11.5]; g = lambda s: q[1] + (D[-1][1] - q[1]) * (s - q[0]) / (D[-1][0] - q[0]); pied = lambda s, t: SU.bas(s, t) + .05
        return mur(D[:n] + [(h, g(h)), D[n]], 2.4, pied, _biais(h)) + mur([(q[0] - 1.5, g(q[0] - 1.5) + 1.0)] + k, 2.4, lambda s, t: SU.bas(s, t) + .9, SOUS_H) + dessous_i()
'''),
    ('    f = lambda s, t: SU.bas(s, VE) - _lame(s) - 2.9; g =', '    if EA > 60: i = None      # la plaque interieure descend jusqu\'a la peau d\'intrados de la langue : plus de fente\n    f = lambda s, t: SU.bas(s, VE) - _lame(s) - 2.9; g ='),
    ('    return mur(i, 1.8, b, h, "joint_noir", .3) + mur([(s, VE + .35)', '    return (mur(i, 1.8, b, h, "joint_noir", .3) if i else Piece()) + mur([(s, VE + .35)'),
    ('    C = np.array([q[:2] for q in coin_i(60, .6)] [::-1] + [(460.0, VI + .6)]); return somme(', '    C = np.array(_trace_i(.6))[::-1]; return somme('),
])
patch("pieces_aile_mecavolet.py", [('(2.6, 7.4), (4.0, 6.6), (4.0, 0)], 16, "caoutchouc_noir")', '(2.6, 7.4), (4.0, 6.6), (4.0, 0)], 12, "caoutchouc_noir")')])
patch("pieces_aile_peau.py", [('a = G.AILERON_H(x)[:, None] + .026 + (G.LONGERON_AR(x)', 'a = G.AILERON_H(x)[:, None] + .036 + (G.LONGERON_AR(x)')])
