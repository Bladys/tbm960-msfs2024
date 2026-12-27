# -*- coding: utf-8 -*-
"""Interieur de porte, gros plan : nous / vrai 960 (video), meme cadrage. Troisieme image : le vrai, eclairci pour voir le relief."""
import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/moteur/travail")
from pbr import *
import base
S = etire(charge_pbr(["CAPOT", "MOTEUR", "FUSELAGE", "HELICE"], pose_porte(3.33, 0)))
# image, cadre en pixels du fichier affiche dans la lecture (1/2.30 de l'original pour 846 et 934 : 2 px d'original par px de camera)
for n, b in (("934", (60, 0, 660, 330)), ("846", (60, 0, 842, 300))):
    t = C9[n]["taille"]; p = Image.open(T + "compartiment/v%s.jpg" % n).convert("RGB").crop(tuple(int(2 * v) for v in b)); base.ZZ[n] = (0, 0, 1); k = 780 / (b[2] - b[0]); A = vue_video_pbr(S, n, b, k); B = p.resize(A.size, Image.LANCZOS); c = np.asarray(B, float) / 255; C = Image.fromarray((255 * np.clip((c * 2.6) ** .75, 0, 1)).astype("uint8")); cote_a_cote([A, B, C], A.height, "porte_zoom_%s.png" % n, ["nous", "vrai 960 (video, %s s)" % n, "vrai 960, eclairci"]); print(A.size)
