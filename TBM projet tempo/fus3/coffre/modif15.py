# -*- coding: utf-8 -*-
from modif1 import rempl
rempl("pieces_fus_coffre.py",[
("""    e = M[:2, 0]; o = M[:2, 3]; t_ = []
    for a, b in zip([K.CAPOT.point([(K.U_HAUT + .55, -70.2)], -.155)[0][:2]] + BAIE(-70.2), BAIE(-70.2) + [K.CAPOT.point([(K.U_BAS - .55, -70.2)], -.155)[0][:2]]):
        a, b = np.asarray(a, float), np.asarray(b, float); s = np.linalg.solve(np.stack([e, a - b], 1), a - o)
        if -.001 <= s[1] <= 1.001: t_.append(float(s[0]))
    x0, x1 = min(t_) - .02, max(t_) + .02; p = extrusion(""",
"""    e = M[:2, 0]; X_ = []
    for v in (-.95, .95):                                                             # les deux rives de la tole : l'embase est inclinee vers l'avant, la rive la plus proche touche la paroi, aucune ne la traverse
        o = M[:2, 3] + v * M[:2, 1]; s0 = M[2, 3] + v * M[2, 1]; t_ = []
        for a, b in zip([K.CAPOT.point([(K.U_HAUT + .55, s0)], -.155)[0][:2]] + BAIE(s0), BAIE(s0) + [K.CAPOT.point([(K.U_BAS - .55, s0)], -.155)[0][:2]]):
            a, b = np.asarray(a, float), np.asarray(b, float); s = np.linalg.solve(np.stack([e, a - b], 1), a - o)
            if -.001 <= s[1] <= 1.001: t_.append(float(s[0]))
        X_.append((min(t_), max(t_)))
    x0, x1 = max(q[0] for q in X_) - .02, min(q[1] for q in X_) + .02; p = extrusion("""),
])
