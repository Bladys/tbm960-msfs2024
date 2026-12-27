import sys, numpy as np, os
from PIL import Image
import geo as G, rend as R, vue as V, apres as A
o = G.OEIL / .0254; cap, tan, demi = [float(v) for v in sys.argv[2].split(",")]
for nom, D in (("sans", R.avion()), ("avec", A.scene(float(sys.argv[1])))): P, X = V.rend(D, o, V.direction(o, cap, tan), np.tan(np.radians(demi)), 1100, 800, "lo"); Image.fromarray(P).save("../travail/loupe_%s.jpg" % nom, quality=88)
