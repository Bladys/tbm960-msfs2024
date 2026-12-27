# -*- coding: utf-8 -*-
"""Meme decoupe et meme etalement de gris pour la photo et pour le rendu tr_<vue> : contr2.py sortie.jpg "vue:x,y,z:largeur:rot" ..."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageFilter
from tracef import VueF
D = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); L = []
def etale(im):
    g = np.asarray(im.convert("L").filter(ImageFilter.GaussianBlur(2))).astype(float); lo, hi = np.percentile(g, 25), np.percentile(g, 99); return Image.fromarray((np.clip((g - lo) / (hi - lo), 0, 1) * 255).astype(np.uint8)).convert("RGB")
for q in sys.argv[2:]:
    k, c, l, rot = q.split(":"); c = tuple(float(v) for v in c.split(",")); l = int(l); V = VueF(k, 4.0); r = Image.open(D + "/vues/tr_%s.png" % k).convert("RGB").resize(V.im.size, Image.LANCZOS); a = V.coupe(c, l, l); V2 = VueF(k, 4.0); V2.im = r; b = V2.coupe(c, l, l)
    L += [etale(i).rotate(float(rot), expand=True).resize((980, 980), Image.LANCZOS) for i in (a, b)]
w = Image.new("RGB", (1966, 986 * (len(L) // 2)))
for i, im in enumerate(L): w.paste(im, ((i % 2) * 986, (i // 2) * 986))
w.save(D + "/ref/" + sys.argv[1], quality=92); print(w.size)
