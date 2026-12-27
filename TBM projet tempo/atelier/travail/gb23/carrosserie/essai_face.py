import sys, os
sys.dont_write_bytecode = True
CO = os.environ["CO"]; sys.path.insert(0, CO)
import chemin, famille
import numpy as np, tolerie as T, pieces_gb23_carrosserie as C
o0 = T.triangule
def tri(P, H, b):
    r = o0(P, H, b); n = len(P) + sum(len(h) for h in H); mx = max(max(t) for t in r[1])
    if mx >= n or len(r[0]) != n: print("FACE FAUTIVE", np.round(np.array(P) * 25.4, 2).tolist(), "points", len(r[0]), "attendus", n)
    return r
T.triangule = tri
try: C.tablier(); print("tablier bon")
except Exception as e: print("erreur", repr(e))
