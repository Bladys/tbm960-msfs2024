import numpy as np
from PIL import Image
import geo as G, vue as V, apres as A
o = G.OEIL / .0254; S = A.scene(100.)
for n, cap, tan, demi in (("bord", -47., -20.5, 5.), ("bord2", -30., -19.5, 5.)):
    P, X = V.rend(S, o, V.direction(o, cap, tan), np.tan(np.radians(demi)), 1000, 700, "zz"); Image.fromarray(P).save("../travail/zoom_%s.jpg" % n, quality=88)
