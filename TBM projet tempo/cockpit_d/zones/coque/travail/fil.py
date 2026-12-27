# -*- coding: utf-8 -*-
"""fil.py ox,oy,oa,vx,vy,va,g sortie ile,ile... [h] [num] : image de la forme avec ses aretes dessinees par-dessus"""
import sys, json, numpy as np
from jours import *
from PIL import Image, ImageDraw
from calque import charge, COL
def fil(v, iles, sortie, cle="b", L=1500, H=1000, num=False, plus=()):
    K = camera(v[:3], v[3:6], v[6]); rend(coque("h" if cle == "h" else "b"), K, L, H, D + "images/_f.png", ciel=(.75, .82, .92), lisse=35); im = Image.open(D + "images/_f.png").convert("RGB").copy(); dr = ImageDraw.Draw(im); o, a, r, g = K[:3], K[3:6], K[6:9], float(K[9]); u = np.cross(r, a)
    def pj(P): d = np.asarray(P, float) - o; z = d @ a; return np.stack([L / 2 + (d @ r) / z / g * H / 2, H / 2 - (d @ u) / z / g * H / 2], 1), z
    d, I = charge()
    for j, n in enumerate(I):
        for c, w in enumerate(iles):
            if w not in (n["ile"], n["noeud"], n["noeud"] + "|" + n["ile"]) or "%d_%s_v" % (j, cle) not in d: continue
            V, Q = d["%d_%s_v" % (j, cle)], d["%d_%s_q" % (j, cle)]; p, z = pj(V)
            for f in Q:
                for x, y in zip(f, np.roll(f, -1)):
                    if x != y and z[x] > 1 and z[y] > 1: dr.line([tuple(p[x]), tuple(p[y])], fill=COL[c % 6], width=1)
    im.save(D + sortie)
if __name__ == "__main__": A = sys.argv[1:]; fil([float(x) for x in A[0].split(",")], A[2].split(","), "images/" + A[1] + ".png", "h" if "h" in A[3:] else "b")
