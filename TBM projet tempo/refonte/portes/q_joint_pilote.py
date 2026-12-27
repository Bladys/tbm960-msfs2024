# -*- coding: utf-8 -*-
"""Deux taches noires sur le joint clair de la porte pilote : quelles faces ? (agrandi x4 + pointage)"""
from v_pilote import *
from pointe import pointe
S = [s for s in S if s["noeud"].startswith(("PORTE_PIL", "PP_", "POR_", "VITRE_PIL"))]
o = lambda p: E[:3, :3] @ np.array(p, float) + E[:3, 3]; g = 3; W = Image.new("RGB", (1510, 620), (20, 20, 20)); Ei = np.linalg.inv(np.vstack([np.array(E)[:3], [0, 0, 0, 1]]))
for k, (nom, v, e, ch, b, P) in enumerate((("montant oblique", (.52, .50, -3.15), (-.55, .30, .15), .36, (90, 20, 340, 120), [(150, 60), (185, 80), (205, 92), (215, 98), (235, 92), (130, 40)]), ("milieu arriere", (.60, .28, -3.70), (-.35, .05, -.55), .30, (290, 240, 390, 340), [(336, 288), (338, 292), (340, 296), (330, 288), (326, 270), (334, 320)]))):
    K = vers(o(np.array(v) + e), o(v), h, ch); im, Q = rend(S, K, 800 * g, 640 * g, None, soleil=(.7, .6, -.4), force=.9, sur=1)
    c = im.crop(tuple(t * g for t in b)); c = c.resize((750, round(750 * c.size[1] / c.size[0])), Image.LANCZOS); W.paste(c.crop((0, 0, 750, 600)), (k * 760, 10)); pointe(S, K, 800 * g, 640 * g, [(x * g, y * g) for x, y in P], nom)
W.save(ICI + "z_joint_pilote.png")
