import time; t0 = time.time()
from rendu import *
S = Scene(TOUT, OUVERT); print(len(S.M), round(time.time() - t0, 1), "s")
im, Q, Z = rend(S, regarde((9.5, .9, -3.6), (0, .1, -3.9), .45), 1200, 600, W + "e_jeu.png", ombres=True, ss=2); print(round(time.time() - t0, 1), "s")
im, Q, Z = rend(S, regarde((9.5, .9, -3.6), (0, .1, -3.9), .45), 1200, 600, W + "e_zebre.png", mode="zebre"); print(round(time.time() - t0, 1), "s")
