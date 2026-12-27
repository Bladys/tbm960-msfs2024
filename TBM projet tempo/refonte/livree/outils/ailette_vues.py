import sys
import numpy as np
from PIL import Image
import avion as A, rendu as R


class Gris:
    def lit(self, nom, uv, emp, lin): return np.tile(np.float32([.55, .55, .55] if lin else [1, .55, 0]), (len(uv), 1))


if __name__ == "__main__":
    L = A.complet(modules=("TBM960_AILE_GAUCHE",), garde=lambda a, b, c, d: a == "TBM960_AILE_GAUCHE" and not c.startswith("TBM960_MECANISME")); S = R.Scene(L, nom="ail"); T = []
    for o, v, c in (((246, 8, 100), (246, 10, -150), .062), ((246, 260, -158), (246, 10, -158.1), .075), ((500, 20, -160), (246, 10, -160), .075), ((60, 60, -160), (246, 10, -160), .11), ((330, 40, -20), (245, 9, -155), .115), ((246, 8, -420), (246, 10, -150), .058)):
        im, _ = R.rendu(S, R.cam(o, v, c, haut=(0, 1, 0) if abs(o[1] - v[1]) < 200 else (0, 0, 1)), 620, 520, Gris(), fond=(.85, .88, .92)); T.append(im)
    S.ferme(); Image.fromarray(np.concatenate([np.concatenate(T[:3], 1), np.concatenate(T[3:], 1)])).save(A.TRAVAIL + "/ailette_gris.png")
