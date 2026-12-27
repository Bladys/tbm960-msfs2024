import sys; sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/src")
import numpy as np, calage as C, rayh as R
np.set_printoptions(precision=2, suppress=True, linewidth=180)


def pl(px, a): return R.plan("dh_pilote", px, (0, 0, 1), a)
for A0 in (-121.2, -121.0):
    for nom, a, P in (("haut av", 2.07, [(513, 625), (507, 680), (500, 740), (496, 772)]), ("haut ar", -2.07, [(566, 625), (560, 680), (553, 740), (548, 772)]), ("bas av", 2.68, [(485, 738), (492, 762), (500, 788), (508, 825), (517, 864)]), ("bas ar", -2.68, [(553, 735), (562, 762), (568, 788), (573, 825), (577, 858)])):
        print(A0, nom, np.array([pl(p, A0 + a)[:2] for p in P]).tolist().__repr__().replace("], [", "  ") if False else np.round([pl(p, A0 + a)[:2] for p in P], 2).tolist())
