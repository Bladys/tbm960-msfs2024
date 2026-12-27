import sys, os, numpy as np
SF = sys.argv[1]; sys.path[:0] = [SF, os.path.dirname(SF)]
from unittest.mock import MagicMock
for m in ("bpy", "bmesh", "mathutils", "mathutils.bvhtree", "mathutils.geometry"): sys.modules[m] = MagicMock()
import cotes_fuselage as F, surface_fuselage as S, surface_lisse as SL, tolerie as T
print("ecart SL - S (mm) et angle des normales (deg) sur le bord des ouvertures")
for n in F.NOMS:
    q, c = F.trou(n); th = T.tour(q.theta(c[:, 0], c[:, 1])); a = c[:, 1]; e = SL.ecart(th, a) * 25.4; ang = np.degrees(np.arccos(np.clip((SL.normale(th, a) * S.normale(th, a)).sum(1), -1, 1))); i = int(np.argmax(np.abs(e)))
    print("%-14s ecart max %6.2f a th %6.1f a %7.1f ; p90 %5.2f ; angle max %5.2f p90 %5.2f" % (n, e[i], np.degrees(th[i]), a[i], np.percentile(np.abs(e), 90), ang.max(), np.percentile(ang, 90)))
