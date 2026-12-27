# -*- coding: utf-8 -*-
"""Rendus de controle de la livree : vues.py <niveau de detail> <vue> ... ; images dans travail/v_<vue>[_L1|_L2].png"""
import sys, time
import numpy as np
from PIL import Image
import avion as A, rendu as R
FOND = (.955, .955, .955)
VUES = {  # nom : (camera(W, H), W, H, soleil)
    "gauche": (lambda W, H: R.ortho(True, (22, -188), 462, W, H), 1900, 700, (.75, .60, .45)), "droite": (lambda W, H: R.ortho(False, (22, -188), 462, W, H), 1900, 700, (-.75, .60, .45)),
    "avant": (lambda W, H: R.cam((0, 14, 700), (0, 14, 0), -260 * H / W), 1900, 720, (.35, .60, .75)), "arriere": (lambda W, H: R.cam((0, 14, -1100), (0, 14, 0), -260 * H / W), 1900, 720, (-.35, .60, -.75)),
    "dessus": (lambda W, H: R.cam((0, 700, -188), (0, 0, -188.01), -230, haut=(0, 0, 1)), 1900, 1640, (.35, .85, .35)), "dessous": (lambda W, H: R.cam((0, -700, -188), (0, 0, -188.01), -230, haut=(0, 0, 1)), 1900, 1640, (.35, -.85, .35)),
    "tq_avg": (lambda W, H: R.cam((420, 110, 330), (10, 16, -165), .27), 1900, 1000, (.75, .60, .45)), "tq_avd": (lambda W, H: R.cam((-420, 110, 330), (-10, 16, -165), .27), 1900, 1000, (-.75, .60, .45)),
    "tq_arg": (lambda W, H: R.cam((430, 150, -640), (0, 20, -200), .30), 1900, 1000, (.75, .60, -.45)), "tq_ard": (lambda W, H: R.cam((-430, 150, -640), (0, 20, -200), .30), 1900, 1000, (-.75, .60, -.45)),
    "capot_g": (lambda W, H: R.cam((300, 10, 10), (22, -5, -60), .13), 1800, 1000, (.75, .60, .45)), "capot_d": (lambda W, H: R.cam((-300, 10, 10), (-22, -5, -60), .13), 1800, 1000, (-.75, .60, .45)),
    "portes_g": (lambda W, H: R.cam((420, 20, -170), (24, 4, -170), .11), 1900, 900, (.75, .60, .25)), "soute_g": (lambda W, H: R.cam((260, 5, -84), (24, -2, -84), .085), 1500, 1000, (.75, .60, .25)),
    "derive_g": (lambda W, H: R.cam((380, 80, -350), (0, 55, -352), .14), 1500, 1200, (.75, .60, .25)), "derive_d": (lambda W, H: R.cam((-380, 80, -350), (0, 55, -352), .14), 1500, 1200, (-.75, .60, .25)),
    "ail_face": (lambda W, H: R.cam((248, 10, 60), (247, 11, -150), .055), 900, 700, (.35, .60, .75)), "ail_cote": (lambda W, H: R.cam((520, 16, -165), (246, 12, -165), .075), 1200, 700, (.75, .60, .45)), "ail_tqav": (lambda W, H: R.cam((420, 60, 20), (246, 9, -158), .075), 1200, 900, (.75, .60, .45)), "ail_dedans": (lambda W, H: R.cam((60, 70, -90), (247, 11, -160), .075), 1200, 800, (-.45, .75, .45)), "ail_dessus": (lambda W, H: R.cam((240, 300, -160), (240, 5, -160.1), .10, haut=(0, 0, 1)), 900, 900, (.35, .85, .35)), "ail_arr": (lambda W, H: R.cam((250, 40, -420), (244, 11, -160), .06), 900, 700, (.35, .60, -.75)), "ail_d": (lambda W, H: R.cam((-420, 60, 20), (-246, 9, -158), .075), 1200, 900, (-.75, .60, .45)),
    "emplanture": (lambda W, H: R.cam((170, 190, -40), (52, -8, -140), .15), 1300, 900, (.55, .75, .35)), "ventre_d": (lambda W, H: R.cam((-330, -60, -60), (-15, -14, -110), .13), 1600, 800, (-.75, .35, .45)), "grille_d": (lambda W, H: R.cam((-300, 10, -330), (-14, 0, -280), .13), 1500, 900, (-.75, .60, -.25)),
    "queue_h": (lambda W, H: R.cam((190, 250, -560), (0, 38, -350), .16), 1500, 1100, (.55, .75, -.35)),
}


def main():
    a = sys.argv[1:]; niv = int(a.pop(0)) if a and a[0].isdigit() else 0; quoi = a or ["gauche", "droite"]; t = time.time(); L = A.complet(niv=niv, garde=A.dehors); S = R.Scene(L, nom="vues"); tex = R.Tex([R.SORTIE, R.TEX]); print("charge %.0f s, %d triangles" % (time.time() - t, len(L.P)), flush=True)
    for v in quoi:
        c, W, H, so = VUES[v]; im, _ = R.rendu(S, c(W, H), W, H, tex, fond=FOND, soleil=so); Image.fromarray(im).save(A.TRAVAIL + "/v_%s%s.png" % (v, "_L%d" % niv if niv else "")); print(v, "%.0f s" % (time.time() - t), flush=True)
    S.ferme()


if __name__ == "__main__": main()
