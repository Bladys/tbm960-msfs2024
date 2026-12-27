import sys; sys.path.insert(0, r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src"); sys.dont_write_bytecode = True
try:
    import scipy; print("SCIPY", scipy.__version__)
except Exception as e: print("SCIPY ABSENT", e)
import numpy as np, cotes_train as K
np.set_printoptions(precision=2, suppress=True)
for f in (0, 40, 95, 108.5):
    try:
        k = f
        E = K.etat(1 if f == 0 else 0 if f == 108.5 else .3 if f == 40 else .12, None if f else 0, 0, 0)
        print("etat", f, len(E), {n: M[:3, 3].round(2).tolist() for n, M in E.items() if n in ("ROUE", "PORTE_G", "ARBRE_PORTES")})
    except Exception as e: print("etat ECHEC", f, repr(e))
import peau_ventre as PV
for x, a in ((0, -80), (6, -60), (-10, -50), (12, -92), (0, -97)):
    try: print("peau", x, a, PV.point_peau(x, a, 0).round(3), PV.normale_peau(x, a).round(3))
    except Exception as e: print("peau ECHEC", x, a, repr(e))
