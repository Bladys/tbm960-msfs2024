# -*- coding: utf-8 -*-
"""Cadre de la porte pilote (porte retiree), quatre vues rapprochees depuis l'exterieur."""
from cale_vrai import *
S = [s for s in charge(["FUSELAGE", "COCKPIT"]) if not s["noeud"].startswith(("PORTE_PIL", "PP_", "POR_", "VITRE_PILOTE", "CABLE_PP"))]; W = Image.new("RGB", (1608, 1340), (20, 20, 20)); Dr = ImageDraw.Draw(W)
V = (("montant oblique (verrous avant)", (1.25, .55, -2.95), (.55, .46, -3.12), .36), ("montant arriere, haut", (1.30, .42, -3.05), (.55, .42, -3.74), .36), ("montant arriere, bas (anneau, verrou)", (1.15, .12, -2.95), (.58, .02, -3.60), .36), ("seuil et marchepied", (1.35, .30, -3.25), (.58, -.20, -3.12), .36))
for k, (n, o, v, c) in enumerate(V):
    im, Q = rend(S, vers(o, v, champ=c), 800, 640, None, soleil=(.8, .6, .1), force=1.0); x, y = (k % 2) * 808, (k // 2) * 670; W.paste(im, (x, y + 26)); Dr.text((x + 8, y + 7), "nous, cadre pilote : " + n, fill=(240, 240, 240)); print(n); noms(S, Q, .02)
W.save(ICI + "v_cadre_pilote.png")
