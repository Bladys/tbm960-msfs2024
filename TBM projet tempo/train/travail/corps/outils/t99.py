# -*- coding: utf-8 -*-
"""Cordons cremes du 960, avec la pose recalee."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, sept as S, t98 as T
np.set_printoptions(precision=2, suppress=True); H, B = "0,24.2,1.6:1.9", "-.6,19.2,1.8:1.7"; d = 2712 / 2000
print("camera", S.CAMS["P"][1], S.CAMS["P"][2])
for q, dy, L in ((H, 0, dict(haut_centre=(330, 352), bas_centre=(330, 405), haut_g=(130, 395), bas_g=(120, 445), haut_d=(560, 405), pave_hg=(208, 212), pave_hd=(445, 200), pave_bg=(208, 348), pave_bd=(447, 345), trait=(330, 262))), (B, 906, dict(haut=(360, 970), bas=(380, 1025), haut_g=(140, 1060), bas_g=(160, 1095), haut_bord=(119, 1098), bas_bord=(123, 1204), nerv_haut=(388, 1068), ecrou_haut=(385, 1140)))):
    for n, (x, y) in L.items(): m = T.brut(q, x * d, y * d - dy); print("%-12s" % n, S.cyl("P", m, 1.88), S.cyl("P", m, 1.82), "Z0", S.sur("P", m, "Z", 0.0), "Z.35", S.sur("P", m, "Z", .35), "Z2.6", S.sur("P", m, "Z", 2.6))
