# k101.py : marques du dessus de la profondeur (vue arrière N2PD) -> (x, a) sur la surface du modèle ; et projection des vis du modèle
import numpy as np, sys
from scipy.optimize import least_squares
from k39 import cam, SRC
sys.path.insert(0, "../../src")
from sansblender import E
from k99 import droite, M
from PIL import Image
P, c = cam("bl"); k = Image.open("../../recherche/empennage/photos/" + SRC["bl"]).size[0] / c["w"]
def lire(pts, cote, deg=-9.3):
    for u, v in pts:
        f = lambda q: (P(droite([[q[0], float(M.y_plan(q[0], q[1], 1)), q[1]]], cote, deg)) * k - (u, v))[0]; r = least_squares(f, [5, -394], x_scale=[1, 1]); print("cote %+d pixel %.1f %.1f : x %.2f a %.2f (reste %.2g)" % (cote, u, v, r.x[0], r.x[1], np.abs(r.fun).max()))
lire([(3777.5, 1633.2), (3820.4, 1636.7)], 1); lire([(3968, 1632.9), (4006, 1628)], -1)
