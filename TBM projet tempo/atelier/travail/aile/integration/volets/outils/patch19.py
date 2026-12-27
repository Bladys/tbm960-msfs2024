# -*- coding: utf-8 -*-
import sys; sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/volets/outils"); sys.dont_write_bytecode = True
from patch1 import patch
patch("pieces_aile_mecavolet.py", [
    ('Q = QUILLES_FIXES[k]; s0, s1 = Q[0][0], JOINT["fixe"]; u =', 'Q = QUILLES_FIXES[k]; s0, s1 = Q[0][0], JOINT["fixe"] + dict(I=1.0, C=1.0, E=3.0)[k]; u ='),
    ('    if moitie == "fixe":      # bourrelet noir colle sur la tranche du joint\n        L = J[-1] * 1.0; L[:, 0] += 2.6; L[[0, -1], 1] -= 4.0; p = p + FO.balaye([tuple(v * K) for v in L], 2.7 * K, 5, "joint_noir", True).T(MR[k])\n',
     '    if moitie == "fixe":      # [M] F-HAHF : trait noir plein de 8,3 a 9,4 mm entre les deux moities : levre de caoutchouc plate, a fleur (.35 mm en retrait), qui s\'arrete a 1,3 mm de la moitie mobile\n        p = p + _levre_joint(base[-1], N[-1], JOINT["mobile"] - 1.3).T(MR[k])\n'),
    ('def _cordon(P, j, sgn, larg=1.5, haut=3.4):\n', '''def _levre_joint(C, N, fin):
    """bande de caoutchouc dans le prolongement de la tranche C (points de la section, mm) jusqu'a l'abscisse fin : solide ferme, bord arriere abattu ; les deux bouts s'arretent .3 mm sous le bord haut"""
    C = C.copy(); C[[0, -1], 1] -= .3; m = len(C); s1 = float(C[0, 0]); V_, F, U = [], [], []; a = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))] * K; R = ((s1 - .02, .35), (fin - .9, .35), (fin, 1.1), (fin, 2.6), (s1 - .02, 2.6)); w = [0, .30, .35, .41, .72, 1.02]
    for c, n in zip(C, N):
        n = np.array([0, n[1], n[2]]); n /= max(np.linalg.norm(n), 1e-9); V_ += [tuple((np.array([s, c[1], c[2]]) - n * r) * K) for s, r in R]
    for i in range(m - 1):
        for j in range(5): k = (j + 1) % 5; F.append((i * 5 + j, i * 5 + k, i * 5 + 5 + k, i * 5 + 5 + j)); U.append([(400 + a[i], w[j]), (400 + a[i], w[j + 1]), (400 + a[i + 1], w[j + 1]), (400 + a[i + 1], w[j])])
    for i in (0, m - 1):
        for j in (1, 2, 3): F.append((i * 5, i * 5 + j, i * 5 + j + 1)); U.append([(396 - 2 * (i > 0) + V_[q][0], V_[q][2]) for q in F[-1]])
    return Piece().ajoute(V_, F, U, "joint_noir")


def _cordon(P, j, sgn, larg=1.5, haut=3.4):
'''),
])
