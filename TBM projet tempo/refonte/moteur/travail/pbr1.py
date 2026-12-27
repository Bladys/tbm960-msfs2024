import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/moteur/travail")
from pbr import *
S = etire(charge_pbr(["CAPOT", "MOTEUR", "FUSELAGE"], pose_porte(3.33, 0)))
for im, b in (("877", (0, 0, 1900, 1549)),):
    k = 960 / (b[2] - b[0]); A = vue_video_pbr(S, im, b, k); B = photo(im, b, k); cote_a_cote([A, B], 780, "pbr_%s.png" % im, ["nous, rendu avec metal et relief", "vrai 960 (video, %s s)" % im])
