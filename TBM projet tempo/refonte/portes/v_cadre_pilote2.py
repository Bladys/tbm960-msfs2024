# -*- coding: utf-8 -*-
"""Cadre pilote de plus pres : garniture du montant arriere, receptacles du montant oblique, montant avant (comme la photo N330KT), bas arriere."""
from cale_vrai import *
from pointe import pointe
S = [s for s in charge(["FUSELAGE", "COCKPIT"]) if not s["noeud"].startswith(("PORTE_PIL", "PP_", "POR_", "VITRE_PILOTE", "SIE_"))]; W = Image.new("RGB", (1608, 1340), (20, 20, 20)); Dr = ImageDraw.Draw(W)
V = (("montant arriere, haut", (1.20, .45, -3.35), (.56, .47, -3.76), .20), ("montant oblique, receptacles", (1.05, .20, -3.45), (.55, .52, -3.24), .30), ("montant avant (voir photo N330KT)", (1.25, .15, -3.45), (.58, .12, -2.93), .42), ("montant arriere, bas", (1.20, .25, -3.15), (.60, -.02, -3.62), .24))
for k, (n, o, v, c) in enumerate(V):
    K = vers(o, v, champ=c); im, Q = rend(S, K, 800, 640, None, soleil=(.8, .6, .1), force=1.0); x, y = (k % 2) * 808, (k // 2) * 670; W.paste(im, (x, y + 26)); Dr.text((x + 8, y + 7), "nous, cadre pilote : " + n, fill=(240, 240, 240)); print(n); noms(S, Q, .02)
W.save(ICI + "v_cadre_pilote2.png")
