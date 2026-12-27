# -*- coding: utf-8 -*-
"""calque.py k x0,y0,x1,y1 larg sortie "ile,ile..." : aretes de la forme (haute) dessinees sur la photo k"""
import sys, json, numpy as np
from PIL import Image, ImageDraw
import cam
def charge():
    with np.load("nappes.npz") as z: d = {k: z[k] for k in z.files}
    return d, json.loads(bytes(d["info"]).decode())
COL = [(255, 60, 60), (60, 200, 255), (255, 220, 0), (90, 255, 90), (255, 120, 255), (255, 160, 60)]
def photo(k, box, larg, gam=.6):
    im = cam.photo(k).crop(box); e = larg / im.size[0]; im = im.resize((larg, int(im.size[1] * e)), Image.LANCZOS); return Image.eval(im, lambda v: min(255, int(255 * (v / 255) ** gam))), e
def calque(k, box, larg, iles, cle="b", gam=.6, plus=(), bords=False):
    d, I = charge(); im, e = photo(k, box, larg, gam); dr = ImageDraw.Draw(im); T = lambda P: (np.asarray(cam.proj(k, np.asarray(P, float))) - box[:2]) * e
    for j, n in enumerate(I):
        for c, w in enumerate(iles):
            if n["ile"] == w or n["noeud"] == w or n["noeud"] + "|" + n["ile"] == w:
                if "%d_%s_v" % (j, cle) not in d: continue
                v, q = d["%d_%s_v" % (j, cle)], d["%d_%s_q" % (j, cle)]; p, z = cam.proj(k, v, True); p = (p - box[:2]) * e; E = {}
                for f in q:
                    for a, b in zip(f, np.roll(f, -1)):
                        if a != b: E[(min(a, b), max(a, b))] = E.get((min(a, b), max(a, b)), 0) + 1
                for (a, b), m in E.items():
                    if (bords and m > 1) or z[a] < 2 or z[b] < 2: continue
                    dr.line([tuple(p[a]), tuple(p[b])], fill=COL[c % 6], width=1)
    for P, c, w in plus: dr.line([tuple(x) for x in T(P)], fill=c, width=w)
    return im
if __name__ == "__main__":
    k, box, larg, out, iles = sys.argv[1:6]; calque(k, tuple(int(x) for x in box.split(",")), int(larg), iles.split(",")).save("images/" + out + ".png")
