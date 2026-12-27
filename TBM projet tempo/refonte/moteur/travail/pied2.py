import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/moteur/travail")
from base import *
S = etire(ensemble(3.33, 0.0))
for im, b, k in (("865d", (960, 300, 1560, 900), 1.0), ("877", (1250, 0, 1760, 510), 1.2), ("874", (1420, 0, 1900, 480), 1.25)):
    o, Q = vue_video(S, im, b, k, deja=True); q = photo(im, b, k); cote_a_cote([o, q], 600, TR + "video_%s.png" % im, ["NOUS (meme camera, seconde %s)" % im[:3], "VRAI 960, seconde %s de la video" % im[:3]]); print(im, "ok")
