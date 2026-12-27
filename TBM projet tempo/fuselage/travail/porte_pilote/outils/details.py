# -*- coding: utf-8 -*-
from triang import *
AH, AD = -117.25, -119.75
L = [("vis haute chant", (213, 285), (245, 275)), ("fente pene haut", (232, 367), (262, 345)), ("fente pene bas", (222, 448), (250, 408)), ("vis sous fente", (135, 728), (160, 633)),
     ("ferrure haut int", (185, 795), (195, 686)), ("ferrure bas int", (187, 855), (195, 737)), ("ferrure milieu bord", (122, 822), (143, 710)),
     ("limite cl/fonce bord", (135, 918), (140, 783)), ("limite cl/fonce int", (263, 908), (250, 777)), ("teton", (167, 975), (166, 836)), ("vis doree", (192, 1143), (168, 968)), ("anneau centre", (343, 1327), (275, 1120)),
     ("gache basse", (300, 1390), (225, 1170)), ("vis basse", (354, 1438), (242, 1213)), ("pointe basse garniture av", (565, 1485), (400, 1248)), ("coin bas arriere garn", (455, 1490), (275, 1258)),
     ("bouche air centre", (540, 885), (347, 773)), ("nez accoudoir", (598, 950), (397, 835)), ("bord garniture milieu", (245, 700), (250, 660)), ("coin haut garniture", (465, 185), (400, 205)),
     ("pointe bas poche", (435, 1283), (333, 1082)), ("limite cl/fonce avant (garniture)", (567, 803), (368, 703)), ("bas porte garniture bord ext", (420, 1508), (262, 1270))]
print("%-34s %8s %8s %8s  prof  ecart" % ("detail (ferme)", "x", "y", "a"))
for n, h, d in L:
    P, e = croise(*ligne("ho", h, AH), *ligne("dh", d, AD)); print("%-34s %8.2f %8.2f %8.2f  %5.2f  %.2f" % (n, *P, prof(P)[0], e))
