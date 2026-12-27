import os, sys
import numpy as np
from pieces import P0
TR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "travail")
C = [np.load(os.path.join(TR, "comp_L%d.npz" % q)) for q in range(5)]
def boite(ids): return C[0]["lo"][ids].min(0), C[0]["hi"][ids].max(0)
if __name__ == "__main__":
    marge = .35; pris = [dict() for _ in range(5)]
    for nom, ids in P0.items():
        lo, hi = boite(ids); s = "%-24s L0 %4d tri [%s..%s]" % (nom, C[0]["nt"][ids].sum(), np.round(lo, 1), np.round(hi, 1))
        for q in range(1, 5):
            l, h = C[q]["lo"], C[q]["hi"]; d = np.flatnonzero(((l >= lo - marge) & (h <= hi + marge)).all(1)); s += "\n      L%d %s" % (q, [(int(i), int(C[q]["nt"][i]), tuple(np.round((l[i] + h[i]) / 2, 1)), tuple(np.round(h[i] - l[i], 1))) for i in d] if q < 3 else [(int(i), int(C[q]["nt"][i])) for i in d])
            for i in d: pris[q].setdefault(int(i), []).append(nom)
        print(s)
    for q in range(1, 5): print("L%d ambigus" % q, {i: v for i, v in pris[q].items() if len(v) > 1})
