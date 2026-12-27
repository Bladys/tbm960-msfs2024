"""ecope.py : la prise d'air sous l'echappement, de pres : notre modele (couleur, sans ombre) ; ou est la bouche ?"""
from vues import *
M_ = ["CAPOT", "MOTEUR"]
V2 = dict(ecope_d=((-1.6, -.10, .75), (-.55, -.17, -.35), .24, (-.5, .8, .5)), ecope_d_face=((-1.15, -.12, .95), (-.52, -.17, -.45), .14, (-.5, .8, .5)))
for m in ("BASE", None):
    pass
S = Scene(M_, FERME, livree=None, q=2048)
for n, (o, c, t, s) in V2.items():
    r = rend(S, regarde(o, c, t), 1000, 700, W + "%s.png" % n, soleil=s); print(n, flush=True)
