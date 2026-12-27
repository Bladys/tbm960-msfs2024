# -*- coding: utf-8 -*-
import sys, math; W = r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier"; sys.dont_write_bytecode = True; sys.path[:0] = [W + "/commun", W + "/aile"]
import chemin, famille as FA, file_attente, bpy, numpy as np, cotes_aile as G, pieces_aile_mecavolet as P, mouv_aile_mecavolet as V
np.set_printoptions(suppress=True, precision=2, linewidth=220)
for j in range(4):
    x = G.FERRURES_LOGEMENT[j]; M = P._axe(j); Q = G.ligne_bielles(x); e = float(G.y_haut(x, Q[2]) - G.y_bas(x, Q[2])); f = e / 6.8; av = -(float(G.LONGERON_AR(x)) - Q[2]) * 25.4 + 4.5; ar = 34 * f + 2
    bas = lambda X, y, z=17.4: max(y, P._plancher(M, X, z, .25 if X < av + 22 else .40 if j == 2 and X > -26 else .19))
    print("ferrure", j, "x %.1f f %.3f av %.1f ar %.1f" % (x, f, av, ar), "bas av", round(bas(av, -46 * f), 1), "av+21", round(bas(av + 21, -46 * f), 1), "av+25", round(bas(av + 25, -46 * f), 1), "ar-4", round(bas(ar - 4, -26 * f), 1), "ar", round(bas(ar, -20 * f), 1), "q", round(max(-36 * f, bas(-20, -99) + 4.5), 1), "-36f", round(-36 * f, 1), "-30f", round(-30 * f, 1), "-54f", round(-54 * f, 1))
for k in "C":
    p = P.coque(k, "mobile"); print("mobile", k, p.shape); print("bord haut j=0", p[:, 0]); print("bord haut j=-1", p[:, -1])
    for t in (-44, 0, 50):
        q = G.RAILS[k].pt(300, 300, t); print("t", t, "x", q[0], "BF a", {n: round(float(getattr(G, n)(float(q[0]))), 2) for n in ("BF", "BORD_FUITE", "BF_VOLET") if hasattr(G, n)})
p = P.coque("I", "fixe"); print("fixe I tete", p[:3, 0], p[:3, -1]); p = P.coque("C", "fixe"); print("fixe C tete", p[0], p[1])
