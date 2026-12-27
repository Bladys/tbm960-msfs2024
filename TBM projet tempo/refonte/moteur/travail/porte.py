# -*- coding: utf-8 -*-
"""Interieur de la porte gauche : nous (metal et relief) et le vrai 960 aux secondes 846, 854 et 934, meme camera."""
import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/moteur/travail")
from pbr import *
import base
S = etire(charge_pbr(["CAPOT", "MOTEUR", "FUSELAGE", "HELICE"], pose_porte(float(sys.argv[1]) if len(sys.argv) > 1 else 3.33, 0)))
for n in sys.argv[2:] or ("846", "854", "934"):
    t = C9[n]["taille"]; p = Image.open(T + "compartiment/v%s.jpg" % n).convert("RGB").crop((0, 0, int(t[0] * 2), int(t[1] * 2))); base.ZZ[n] = (0, 0, 1); b = (0, 0, int(t[0]), int(t[1])); k = 860 / t[1]; A = vue_video_pbr(S, n, b, k); B = p.resize(A.size, Image.LANCZOS); cote_a_cote([A, B], A.height, "porte_%s.png" % n, ["nous", "vrai 960 (video, %s s)" % n]); print(A.size)
