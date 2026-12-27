import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/moteur/travail")
from base import *
S = etire(ensemble(3.33, 0.0, ("CAPOT", "MOTEUR", "FUSELAGE", "TRAIN")))
for im in ("865g", "865d", "873", "906", "874", "877"):
    q = Image.open(T + "compartiment/zz%s.png" % im); print(im, q.size)
    b = (0, 0, q.width, q.height); k = 900 / q.width; o, Q = vue_video(S, im, b, k, deja=True, nom=TR + "ens_%s.png" % im); cote_a_cote([o, photo(im, b, k)], o.height, TR + "ensemble_%s.png" % im, ["NOUS, meme camera", "VRAI 960, seconde " + im[:3]]); print("==", im); noms(S, Q, .005)
