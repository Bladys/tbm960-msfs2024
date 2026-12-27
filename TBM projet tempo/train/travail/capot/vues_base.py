# liste des vues de controle -> vues_base.json
import json, numpy as np, sys
V = [dict(nom="ventre", centre=(0, -24, -57), dir=(0, -1, .10), large=50, ratio=.8, haut=(0, 0, 1)),
     dict(nom="ventre_av_g", centre=(4, -23, -56), dir=(.75, -.75, .55), large=46),
     dict(nom="ventre_av_d", centre=(-4, -23, -56), dir=(-.75, -.75, .55), large=46),
     dict(nom="ventre_ar_g", centre=(4, -23, -58), dir=(.55, -.8, -.8), large=46),
     dict(nom="flanc_g", centre=(8, -10, -45), dir=(1, -.12, .12), large=88, ratio=.55),
     dict(nom="flanc_d", centre=(-8, -10, -45), dir=(-1, -.12, .12), large=88, ratio=.55),
     dict(nom="moteur_g", centre=(6, -8, -52), dir=(1, -.10, .1), large=60, cache=["CAPOT"]),
     dict(nom="moteur_d", centre=(-6, -8, -52), dir=(-1, -.10, .1), large=60, cache=["CAPOT"]),
     dict(nom="moteur_bas", centre=(0, -16, -50), dir=(0, -1, .12), large=62, cache=["CAPOT"], haut=(0, 0, 1)),
     dict(nom="moteur_bas_g", centre=(2, -14, -52), dir=(.7, -.75, .5), large=50, cache=["CAPOT"]),
     dict(nom="moteur_bas_d", centre=(-2, -14, -52), dir=(-.7, -.75, .5), large=50, cache=["CAPOT"]),
     dict(nom="cloison_ar", centre=(0, -6, -76), dir=(.25, .1, -1), large=52, ratio=.95, cache=["CAPOT"]),
     dict(nom="face", centre=(0, -8, -10), dir=(.12, -.10, 1), large=54, ratio=.9)]
json.dump(V, open("vues_base.json", "w"))
