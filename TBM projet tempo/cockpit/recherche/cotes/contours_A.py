import json, numpy as np
from droites import *
from mire import planche, lu
C = json.load(open("contours.json"))
def r(nom, c, coins, w=7, mode="creux", marge=.12):
    q = [lu(c, *p)[1] for p in coins]; n = lu(c, *coins[0])[0]; k, e, p = rect(n, q, w, mode, marge, bavard=False); C.setdefault(nom, {})[n] = k.round(2).tolist(); print(nom, n, k.round(1).tolist(), "cotes px", np.linalg.norm(np.roll(k, -1, 0) - k, axis=1).round(1), "rms", np.round(e, 2), "part", np.round(p, 2))
r("GDU_M", "a2", [(88, 497), (1100, 504), (1090, 1170), (97, 1158)])
r("GDU_L", "a1", [(350, 326), (1428, 336), (1443, 1050), (402, 1030)])
r("GDU_R", "a3", [(97, 350), (1107, 355), (1035, 1012), (62, 1003)])
r("GMC", "a2", [(197, 345), (1088, 348), (1080, 487), (197, 484)])
r("MD", "a1", [(900, 104), (1396, 109), (1398, 326), (909, 320)])
r("GTC1", "a2", [(247, 1185), (824, 1192), (826, 1551), (234, 1542)])
json.dump(C, open("contours.json", "w"), indent=0)
planche([("A", np.array(p), k + str(i)) for k, d in C.items() for i, p in enumerate(d["A"])], "z/ctl_cA.png", k=6, h=16, W=8)
