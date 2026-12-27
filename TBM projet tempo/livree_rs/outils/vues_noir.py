import sys, time
import numpy as np
from PIL import Image
import avion as A, rendu as R
t = time.time(); L = A.complet(garde=lambda *k: A.dehors(*k) and k[0] != "TBM960_MOTEUR"); S = R.Scene(L, nom="vn"); tex = R.Tex([R.NOIR, R.TEX]); W, H = 1300, 760
V = {"dessus": R.cam((0, 700, -188), (0, 0, -188), -165, haut=(0, 0, 1)), "dessous": R.cam((0, -700, -188), (0, 0, -188), -165, haut=(0, 0, 1)), "avant": R.cam((0, 10, 700), (0, 10, 0), -160), "arriere": R.cam((0, 25, -1100), (0, 25, 0), -160)}
for k in sys.argv[1:] or V: im, _ = R.rendu(S, V[k], W, H, tex, fond=(.80, .82, .85), soleil=(.4, .8, .45) if k != "dessous" else (.3, -.8, .3)); Image.fromarray(im).save(A.TRAVAIL + "/noir_%s.png" % k); print(k, round(time.time() - t, 1), flush=True)
S.ferme()
