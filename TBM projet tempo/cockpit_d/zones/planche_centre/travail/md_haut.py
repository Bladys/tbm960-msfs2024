import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/planche_centre/src"); sys.dont_write_bytecode = True
import superpose as S, numpy as np
from PIL import Image, ImageDraw
from redresse import *
S.CN.HAUTES = False; S.CN.construit(); O = [o for o in S.ES.OBJ if o.ou == "BAS" and o.name.startswith(("GAU_007", "GAU_008"))]; n = O[0].M[:3, 2]; n = n / np.linalg.norm(n); M0 = [o.M.copy() for o in O]; print([o.name for o in O], n)
S.VUES["mdg"] = ("bandeau", -312, -160, -31, 42); S.VUES["hg"] = ("bandeau", -312, -268, 10, 42); S.VUES["bd"] = ("bandeau", -206, -162, -30, 5)
Z = S.Z; F = []
for k, vue, larg in (("E", "hg", 900), ("E", "bd", 900), ("N", "mdg", 1400), ("A", "mdg", 1400)):
    for d in (-6.0, -7.4):
        for o, m in zip(O, M0): o.M = m.copy(); o.M[:3, 3] = m[:3, 3] + n * d / 25.4
        S.OBJ = O; S.ARETES = [(o, S.aretes(o)) for o in O]; S.fait(k, vue, larg); im = Image.open(Z + "s_%s_%s.jpg" % (k, vue)); im.save(Z + "h_%s_%s_%d.jpg" % (k, vue, round(-d * 10)), quality=90); F.append((k, vue, d, im.size))
print(F)
