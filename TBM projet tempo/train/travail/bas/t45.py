import sys, math, numpy as np
sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/travail/bas/"); import t31 as T
import cotes_train as K
for v, (y, z), rj, g in (("6prd11_f", K.COMPAS_HAUT_T[1:], .67, "TOURNANT"), ("a08_f", K.COMPAS_BAS_T[1:], .60, "COULISSANT")):
    V = T.Vue(v)
    try: L = T.LOC[g]
    except KeyError: L = None
    print(v, g, list(T.LOC)[:6])
    for a in range(-90, 121, 15):
        P = np.array([[s * 1.13, y + rj * math.sin(math.radians(a)), z + rj * math.cos(math.radians(a))] for s in (-1, 1)])
        try: print(a, np.round(V.proj(g, P, L), 1).tolist())
        except Exception as e: print("err", e); break
