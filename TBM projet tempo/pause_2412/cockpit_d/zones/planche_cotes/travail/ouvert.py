# -*- coding: utf-8 -*-
"""ouvert.py : apercu d'une piece mobile a une position donnee.  python ouvert.py bas|haut noeud position nom:plan:u:v:d:cap:site:champ"""
import sys, math
SRC = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/planche_cotes/src"; sys.path.insert(0, SRC); arg = sys.argv[1:]; sys.argv = ["apercu.py"]
import apercu as Q, numpy as np
import construit as K; K.objet = Q.objet; K.tourne = Q.tourne
import gtc, geo; gtc.mot = lambda *a, **k: geo.Piece(); K.monte()
import pieces as P
m = next(m for m in P.MOUVEMENTS if m["noeud"] == arg[1]); Q.tourne(arg[1], m, float(m["positions"].get(arg[2], arg[2]) if arg[2] in m["positions"] else arg[2]))
q = arg[0]; hauts = {x[0].split("__")[0] for x in Q.SCENE if x[1] == "HAUT"}; C = [x for x in Q.SCENE if "LUM" not in x[0] and ((x[1] == "BAS") if q == "bas" else (x[1] == "HAUT" or x[0] not in hauts))]; PL = dict(bas=K.BAS, col=K.COL, fond=K.FOND)
def vise(pt, d, cap, site, champ, pl): p = np.asarray(pt, float); n, h = pl.n, pl.v; u = np.cross(h, n); c, s = math.radians(cap), math.radians(site); return dict(oeil=p + (n * math.cos(c) * math.cos(s) + u * math.sin(c) * math.cos(s) + h * math.sin(s)) * d / 25.4, vise=p, champ=champ, haut=h)
for x in arg[3:]: n, pl, u, v, d, cap, site, champ = x.split(":"); u, v, d, cap, site, champ = map(float, (u, v, d, cap, site, champ)); print(n); Q.dessine(C, f="H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/planche_cotes/travail/rendus/z_%s.png" % n, W=1000, H=750, **vise(PL[pl].p(u, v), d, cap, site, champ, PL[pl]))
