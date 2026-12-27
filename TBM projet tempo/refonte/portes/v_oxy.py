# -*- coding: utf-8 -*-
"""Trappe de remplissage d'oxygene (KARMAN_PORTE_OXY) : fermee et ouverte."""
from cale_portes import *
I = []; S = charge(["FUSELAGE"], {}); V = np.concatenate([s["V"] for s in S if s["noeud"].startswith("KARMAN_PORTE_OXY")]).astype(float); c = V.mean((0, 1)); print("trappe oxygene :", len(V), "t ; centre", c.round(3), "boite", V.min((0, 1)).round(3), V.max((0, 1)).round(3), "matieres", sorted({(s["noeud"], s["mat"], len(s["V"])) for s in S if "OXY" in s["noeud"]}))
n = np.cross(V[:, 1] - V[:, 0], V[:, 2] - V[:, 0]).sum(0); n /= np.linalg.norm(n) + 1e-12; d = np.array([np.sign(c[0]) * .9, .25, .35]); d /= np.linalg.norm(d)
for t, q in (("fermee", {}), ("ouverte", dict(FUSELAGE=dict(TRAPPE_OXYGENE=2.0)))):
    S = charge(["FUSELAGE", "AILE_GAUCHE", "AILE_DROITE"], q); K = vers(c + d * .75, c, champ=.32); im, Q = rend(S, K, 800, 620, None, soleil=tuple(d + np.array([.1, .6, .2])), force=1.); im = im.convert("RGB"); ImageDraw.Draw(im).text((8, 6), "trappe d'oxygene " + t, fill=(255, 255, 255)); I.append(im)
W = Image.new("RGB", (1608, 620), (20, 20, 20)); W.paste(I[0], (0, 0)); W.paste(I[1], (808, 0)); W.save(ICI + "v_oxygene.png")
