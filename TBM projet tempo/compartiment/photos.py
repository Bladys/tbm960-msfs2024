import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "fuselage", "pointage"))
import numpy as np, lignes as LI, calque as CQ
from PIL import Image
for ph, c in (("fhahf554", 1), ("n330kt", 1), ("n961pg", -1), ("usine", 1), ("fhahf651", 1), ("n960dh", 1)):
    L = LI.courbes(c); T = np.concatenate(list(L.values())); P = CQ.proj(ph, T); W = Image.open(os.path.join(CQ.ICI, "photos", ph + ".jpg")).size; ok = (P[:, 0] > 0) & (P[:, 0] < W[0]) & (P[:, 1] > 0) & (P[:, 1] < W[1]); print(ph, W, "visibles %d/%d" % (ok.sum(), len(P)), P[ok].min(0) if ok.any() else "", P[ok].max(0) if ok.any() else "")
