# -*- coding: utf-8 -*-
"""Nos vues pour la planche de comparaison, memes cadrages que les images du proprietaire, sans carte graphique (le simulateur peut tourner). Rendu 2 x puis reduit. vues_planche.py [nom ...] ; deja faites : sautees sauf si nommees."""
import json, os, sys, time
import numpy as np
from PIL import Image
import avion as A, rendu as R
J = json.load(open(A.TRAVAIL + "/cam_3q.json")); CW, F = 1500, 2


def face(devant, y, large): return lambda W, H: R.cam((0, y, 700 if devant else -1100), (0, y, 0), -large * H / W / 2)


VUES = {  # nom : (camera(W, H), hauteur pour une largeur de 1500, soleil)
    "3q": (lambda W, H: R.cam(J["oeil"], J["vise"], J["champ"], J["haut"]), 757, (.75, .55, .55)),
    "gauche": (lambda W, H: R.ortho(True, (21.4, -188), 446.6, W, H), 604, (.75, .60, .45)), "droite": (lambda W, H: R.ortho(False, (21.4, -188), 446.6, W, H), 604, (-.75, .60, .45)),
    "avant": (face(True, 22, 527), 513, (.35, .60, .75)), "arriere": (face(False, 22, 527), 513, (-.35, .60, -.75)),
    "dessus": (lambda W, H: R.cam((0, 700, -188), (0, 0, -188.01), -530 * H / W / 2, (0, 0, 1)), 1290, (.35, .85, .35)),
    "nez_g": (lambda W, H: R.ortho(True, (-5, -52), 150, W, H), 600, (.75, .60, .45)), "nez_d": (lambda W, H: R.ortho(False, (-5, -52), 150, W, H), 600, (-.75, .60, .45)),
    "derive_g": (lambda W, H: R.ortho(True, (54, -345), 170, W, H), 1000, (.75, .60, .25)), "derive_d": (lambda W, H: R.ortho(False, (54, -345), 170, W, H), 1000, (-.75, .60, .25)),
    "helice": (face(True, 0, 128), 1100, (.35, .60, .75)), "ailette": (lambda W, H: R.cam((248 + 60, 14, 160), (243, 10, -150), .062, (0, 1, 0)), 900, (.45, .60, .65)),
}
if __name__ == "__main__":
    quoi = sys.argv[1:] or [v for v in VUES if not os.path.exists(A.TRAVAIL + "/pl_%s.png" % v)]; t = time.time(); L = A.complet(garde=A.dehors); S = R.Scene(L, nom="planche"); T = R.Tex([R.SORTIE, R.TEX]); print("scene prete %.0f s" % (time.time() - t), flush=True)
    for v in quoi:
        c, h, so = VUES[v]; W, H = CW * F, h * F; im, _ = R.rendu(S, c(W, H), W, H, T, fond=(.985, .985, .985), soleil=so, contraste=1.28); Image.fromarray(im).resize((CW, h), Image.LANCZOS).save(A.TRAVAIL + "/pl_%s.png" % v); print("%-10s %.0f s" % (v, time.time() - t), flush=True)
    S.ferme(); print("FINI", flush=True)
