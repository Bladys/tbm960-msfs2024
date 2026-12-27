# vues du ventre : camera A (photo de face) dans le cadre des images 12, 11 et 3l95vt, et vues libres rapprochees -> vues_ventre.json
import json, numpy as np
from faisceau_b import *
v = np.load("faisceau_b.npy"); P, i = unpack(v); ca = cam(v[i:i+7], CA)
def C(x0, y0, w, h): return dict(R=np.asarray(ca.R).tolist(), t=np.asarray(ca.t).tolist(), f=float(ca.f), c=list(map(float, ca.c)), x0=x0, y0=y0, w=w, h=h)
E = [1, .35, 0, 0]
V = [dict(nom="ph12", cam=C(400.45, 61.45, 1.0259*1172, 1.0259*938), taille=1172, etat=E, lum=.8),
     dict(nom="ph11", cam=C(-459.84, 61.25, 1.0265*1172, 1.0265*938), taille=1172, etat=E, lum=.8),
     dict(nom="phz", cam=C(0, 0, 1172, 938), taille=1172, etat=E, lum=.8),
     dict(nom="v_goulotte", centre=(-10, -24, -47), dir=(-.35, -1, .55), large=9, haut=(0, 1, 0)),
     dict(nom="v_goulotte_ar", centre=(-10, -24, -47.3), dir=(-.25, -.8, -.75), large=9),
     dict(nom="v_ouies", centre=(10, -24, -55), dir=(.35, -1, -.55), large=20),
     dict(nom="v_ouie_joue", centre=(11, -24.3, -52), dir=(1, -.5, -.6), large=7),
     dict(nom="v_mat", centre=(14, -24.5, -65.5), dir=(.8, -.5, .7), large=12),
     dict(nom="v_bord_av", centre=(0, -24, -45.6), dir=(.15, -1, .5), large=15, ratio=.55, haut=(0, 1, 0), cache=["BAS_", "ROUE_", "PHARE_", "ETIQUETTE", "CORPS"]),
     dict(nom="v_coin", centre=(5.6, -23.8, -45.4), dir=(-.25, -.5, -1), large=6),
     dict(nom="v_goulotte_dedans", centre=(-10, -22.5, -45.5), dir=(.5, .9, .6), large=11, seul=["CAPOT_INF", "CAPOT_AV_INF", "VIS_CAPOT_INF", "GOULOTTE", "OUIES"]),
     dict(nom="v_dessus", centre=(0, -23, -57), dir=(0, 1, -.15), large=46, ratio=.9, haut=(0, 0, 1), seul=["CAPOT_INF", "CAPOT_AV_INF", "VIS_CAPOT_INF", "OUIES", "GOULOTTE", "DRAINS", "VIROLE_AR", "TRAPPE", "RADIATEUR", "SORTIES_SEP", "CONDUIT"])]
json.dump(V, open("vues_ventre.json", "w"))
