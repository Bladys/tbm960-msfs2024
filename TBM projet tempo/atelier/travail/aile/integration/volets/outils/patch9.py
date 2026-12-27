# -*- coding: utf-8 -*-
import sys; sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/volets/outils"); sys.dont_write_bytecode = True
from patch1 import patch
patch("pieces_aile_mecavolet.py", [
    # normale de la facette elle-meme : les coupelles des vis du carenage externe s'enfoncaient d'un cote
    ('if prof is None: j = int(np.argmin(L[:, 1])); return np.r_[L[j], M[j]]', 'if prof is None: j = int(np.argmin(L[:, 1])); return np.r_[L[j], M[j], L[j] * 0]'),
    ('return np.r_[L[a] * (1 - w) + L[b] * w, M[a] * (1 - w) + M[b] * w]\n        return np.r_[L[o[2]], M[o[2]]]', 'return np.r_[L[a] * (1 - w) + L[b] * w, M[a] * (1 - w) + M[b] * w, L[b] - L[a]]\n        return np.r_[L[o[2]], M[o[2]], L[o[2]] - L[o[1]]]'),
    ('    return q[:3], q[3:] / np.linalg.norm(q[3:])\n', '    g = np.cross(Q[i + 1, :3] - Q[i, :3], q[6:9]); g = q[3:6] if prof is None or np.linalg.norm(g) < 1e-6 else g * np.sign(g @ q[3:6]); return q[:3], g / np.linalg.norm(g)      # normale de la facette (celle des sommets est penchee de quelques degres)\n'),
    # moteur, enferme sous le plancher : aretes vives
    ('plat = lambda C, a, b, c=.8, fin=g:', 'plat = lambda C, a, b, c=0, fin=g:'),
    ('(-41, 59), (-47, 51)], 51.6, 56, .5) + plat(', '(-41, 59), (-47, 51)], 51.6, 56) + plat('),
    ('p = p + plaque(coins([(-76, -55, 2), (27, -55, 2), (27, 51.5, 2), (-76, 51.5, 2)]), 39, 48, [(coins([(-60, -30, 9), (20, -30, 9), (20, 34, 9), (-60, 34, 9)], 30), None)], fin=g, ch=.6)', 'p = p + plaque([(-76, -55), (27, -55), (27, 51.5), (-76, 51.5)], 39, 48, [(coins([(-60, -30, 9), (20, -30, 9), (20, 34, 9), (-60, 34, 9)], 90), None)], fin=g, ch=.3)'),
])
patch("pieces_aile_peau.py", [
    ('        if k == 0: P[0, :, 0] = X0 + .02; P[0, :, 1] = y_haut(P[0, :, 0], P[0, :, 2]) - np.minimum(D[0], .13)\n', '        if k == 0: P[0, :, 0] = X0 + .02; P[0, :, 1] = y_haut(P[0, :, 0], P[0, :, 2]) - np.minimum(D[0], .13)\n        else:      # bord du cote de l\'aileron : dans le plan du bout de la peau (t = 27), il en sortait de 2,8 mm\n            for _ in range(3): P[-1, :, 0] -= np.maximum(G.RAIL_E.sht(P[-1])[:, 2] - 26.5, 0) / 25.4; P[-1, 5:, 1] = y_haut(P[-1, 5:, 0], P[-1, 5:, 2]) - .13\n'),
])
