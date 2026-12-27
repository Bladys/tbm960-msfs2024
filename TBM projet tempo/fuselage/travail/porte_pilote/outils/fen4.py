"""coupe reelle (maillages) de la fente de la poignee : section des triangles de PP_GARNITURE_HAUT et PP_BORDS_EMBRASURE par le plan q = cste, en (v, d)"""
from pts25 import *
import sys
z = np.load("vitre.npz"); q0 = float(sys.argv[1]) if len(sys.argv) > 1 else 1.0
from PIL import Image, ImageDraw
S = 700; im = Image.new("RGB", (int(1.6 * S), int(1.3 * S)), (250, 250, 250)); g = ImageDraw.Draw(im); X_ = lambda v: (v + 1.25) * S; Y_ = lambda d: (-1.25 - d) * S
for nom, col in (("PP_GARNITURE_HAUT", (200, 120, 60)), ("PP_BORDS_EMBRASURE", (20, 20, 20)), ("VITRE_PILOTE_CADRE_INT", (60, 90, 220))):
    if nom + ":v" not in z.files: print("manque", nom, z.files); continue
    V, T_ = z[nom + ":v"], z[nom + ":t"]; r = REL(V); q = (V[:, 2] + 129.2) * .809 - (V[:, 1] - 22.2) * .588 - q0; v = (V[:, 2] + 129.2) * .588 + (V[:, 1] - 22.2) * .809; d = r[2]
    s = q[T_] > 0; k = np.nonzero(s.any(1) & ~s.all(1))[0]
    for t in T_[k]:
        P = []
        for a, b in ((0, 1), (1, 2), (2, 0)):
            i, j = t[a], t[b]
            if (q[i] > 0) != (q[j] > 0): u = q[i] / (q[i] - q[j]); P.append((v[i] + u * (v[j] - v[i]), d[i] + u * (d[j] - d[i])))
        if len(P) == 2 and max(abs(P[0][0]), abs(P[1][0])) < 1.6: g.line([(X_(P[0][0]), Y_(P[0][1])), (X_(P[1][0]), Y_(P[1][1]))], fill=col, width=3)
for i in range(13): g.text((X_(-1.2 + .1 * i * 1.2) , 2), "%.2f" % (-1.2 + .12 * i), fill=(200, 0, 0)); g.text((2, Y_(-1.25 - .1 * i)), "%.2f" % (-1.25 - .1 * i), fill=(200, 0, 0))
im.save("../vues/zf4.png"); print(im.size)
