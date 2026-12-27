# -*- coding: utf-8 -*-
"""Memes lectures sur la photo de face avec la camera recalee par le module bas (cam_face.json), pour comparer."""
import sys, os, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from trace import Photo, K, TR
J = json.load(open(TR + "/travail/bas/cam_face.json"))
def face(n, j=J):
    A = Photo(n)
    if j: A.c = dict(A.c, f=j["f"], c=j["c"]); A.R, A.t = np.array(j["R"]), np.array(j["t"]); A.Ri = A.R.T
    return A
M = [(330, 292), (300, 300), (260, 317), (230, 335), (205, 358), (195, 380), (194, 395), (198, 415), (207, 440), (810, 292), (840, 302), (870, 318), (900, 340), (920, 362), (932, 385), (934, 400), (930, 420)]
if __name__ == "__main__":
    for nom, j in (("aopa", None), ("face", J)):
        A, B = face("6prd11", j), face("7b222a", j); C, _ = A.rayon(500, 300); print("=====", nom, "oeil", C.round(2))
        for y in (14.1, 14.2, 14.3, 14.4, 14.5, 14.63):
            Q = np.array([A.sur(u, v, "Y", y)[[0, 2]] for u, v in M]); W = np.c_[2 * Q, np.ones(len(Q))]; s = np.linalg.lstsq(W, (Q ** 2).sum(1), rcond=None)[0]; r = np.sqrt(s[2] + s[0] ** 2 + s[1] ** 2)
            print("   Y %.2f bouche centre (%.3f, %.3f) r %.3f ecart %.3f" % (y, s[0], s[1], r, np.std(np.hypot(*(Q - s[:2]).T) - r)))
        for z in (2.36, 2.95): print("   index : face rouge a Z", z, [tuple(B.sur(u, v, "Z", z)[:2].round(2)) for u, v in ((540, 662), (635, 662), (540, 742), (635, 742))])
