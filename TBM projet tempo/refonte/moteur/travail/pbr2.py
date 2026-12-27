import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/moteur/travail")
from pbr import *
S = etire(charge_pbr(["CAPOT", "MOTEUR", "FUSELAGE"], pose_porte(3.33, 0)))
for a in sys.argv[1:]:
    im, b, nom = a.split(":"); b = tuple(int(x) for x in b.split(",")); k = 960 / (b[2] - b[0]); A = vue_video_pbr(S, im, b, k); B = photo(im, b, k); cote_a_cote([A, B], A.height, nom, ["nous (metal, relief, ombrage lisse)", "vrai 960 (video, %s s)" % im])
    print(nom, A.size)
