# -*- coding: utf-8 -*-
"""Bord bas de la porte (loquets, crochet, event, agrafe) : nous / vrai 960 a 934 s, tres pres."""
import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/moteur/travail")
from pbr import *
import base
S = etire(charge_pbr(["CAPOT", "MOTEUR", "FUSELAGE", "HELICE"], pose_porte(3.33, 0))); base.ZZ["934"] = (0, 0, 1); base.ZZ["846"] = (0, 0, 1); R = []
P = {n: Image.open(T + "compartiment/v%s.jpg" % n).convert("RGB") for n in ("934", "846")}
for n, b, t in (("934", (120, 60, 330, 220), "avant et milieu"), ("934", (330, 0, 660, 110), "event, bande arriere"), ("846", (60, 60, 230, 210), "loquet avant et crochet")):
    k = 760 / (b[2] - b[0]); A = vue_video_pbr(S, n, b, k); B = P[n].crop(tuple(int(2 * v) for v in b)).resize(A.size, Image.LANCZOS); c = np.asarray(B, float) / 255; C = Image.fromarray((255 * np.clip((c * 2.0) ** .8, 0, 1)).astype("uint8")); R.append(cote_a_cote([A, C], A.height, "tmp_porte.png", ["nous", "vrai 960 (video, %s s), eclairci : %s" % (n, t)]))
W = Image.new("RGB", (max(q.width for q in R), sum(q.height for q in R) + 12), (255, 255, 255)); y = 0
for q in R: W.paste(q, (0, y)); y += q.height + 6
W.save(TR + "porte_details.png"); print(W.size)
