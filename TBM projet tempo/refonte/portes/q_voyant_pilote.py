# -*- coding: utf-8 -*-
"""Voyants interieurs de la porte pilote (POR_012_*) : que voit-on vraiment, au repos et porte deverrouillee ?"""
import json
from pointe import *
J = json.load(open(ICI + "cameras.json"))["930_4_porte_pilote_dedans_depuis_dehors.png"]; K = np.array(J["cam"], np.float32); L, H = J["taille"]; g = 4; W = 900; h = round(W * H / L)
S = charge(["FUSELAGE", "COCKPIT"]); S = [s for s in S if s["noeud"].startswith(("PORTE_PIL", "PP_", "POR_", "VITRE_PIL"))]
im, Q = rend(S, K, W * g, h * g, None, soleil=(.8, .5, -.2), force=1.1, sur=1); O = Image.new("RGB", (1640, 820), (20, 20, 20))
for k, (x, y) in enumerate(((115, 265), (627, 200), (766, 392), (443, 843))):
    c = im.crop(((x - 25) * g, (y - 25) * g, (x + 25) * g, (y + 25) * g)).resize((400, 400), Image.LANCZOS); O.paste(c, (k * 410, 0))
b = im.crop((90 * g, 120 * g, 290 * g, 240 * g)).resize((680, 408), Image.LANCZOS); O.paste(b, (0, 410)); b = im.crop((440 * g, 640 * g, 820 * g, 830 * g)).resize((820, 410), Image.LANCZOS); O.paste(b, (700, 410)); O.save(ICI + "z_voyants_pilote.png")
pointe(S, K, W * g, h * g, [(int(x * g), int(y * g)) for x, y in ((112, 262), (112, 272), (112, 278), (627, 200), (766, 392), (443, 843), (185, 185))], "voyants")
for s in S:
    if s["noeud"].startswith("POR_012"): V = s["V"].reshape(-1, 3); print(s["noeud"], s["mat"], len(s["V"]), "t, boite mm", ((V.max(0) - V.min(0)) * 1000).round(1))
