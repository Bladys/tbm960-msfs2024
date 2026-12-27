# -*- coding: utf-8 -*-
"""zoom.py : gros plans de l'apercu logiciel.  python zoom.py bas|haut nom:plan:u:v:d:cap:site:champ ...   (textes=1 pour les gravures)"""
import sys, math, os
SRC = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/planche_cotes/src"; sys.path.insert(0, SRC); arg = sys.argv[1:]; sys.argv = ["apercu.py"]
import apercu as Q, numpy as np
import construit as K; K.objet = Q.objet; K.tourne = Q.tourne
import gtc, geo; gtc.mot = lambda *a, **k: geo.Piece(); K.monte()
q = arg[0]; hauts = {x[0].split("__")[0] for x in Q.SCENE if x[1] == "HAUT"}; C = [x for x in Q.SCENE if "LUM" not in x[0] and ((x[1] == "BAS") if q == "bas" else (x[1] == "HAUT" or x[0] not in hauts))]; PL = dict(bas=K.BAS, col=K.COL, fond=K.FOND)
def vise(pt, d, cap, site, champ, pl): p = np.asarray(pt, float); n, h = pl.n, pl.v; u = np.cross(h, n); c, s = math.radians(cap), math.radians(site); return dict(oeil=p + (n * math.cos(c) * math.cos(s) + u * math.sin(c) * math.cos(s) + h * math.sin(s)) * d / 25.4, vise=p, champ=champ, haut=h)
for x in arg[1:]: n, pl, u, v, d, cap, site, champ = x.split(":"); u, v, d, cap, site, champ = map(float, (u, v, d, cap, site, champ)); print(n); Q.dessine(C, f="H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/planche_cotes/travail/rendus/z_%s.png" % n, W=1000, H=750, **vise(PL[pl].p(u, v), d, cap, site, champ, PL[pl]))
