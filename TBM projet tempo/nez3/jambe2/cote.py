# -*- coding: utf-8 -*-
"""Planche photo | avant | apres pour une vue calee. usage : cote.py sortie.png vue dossierA [dossierB ...] [cadre=x0,y0,x1,y1 en pixels du rendu 1172 x 938] [g=gamma]"""
import sys, json, os
from PIL import Image, ImageDraw
W = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"; J = W + "/nez3/jambe2/"
A = [a for a in sys.argv[1:] if "=" not in a]; Q = dict(a.split("=", 1) for a in sys.argv[1:] if "=" in a); out, v, dos = A[0], A[1], A[2:]
vues = json.load(open(J + "vues.json")); q = vues[v]; im = Image.open(W + "/train/" + q["fichier"]).convert("RGB"); H = q["w"] * 938 / 1172
if im.size == (1172, 938) or "vues/" in q["fichier"]: ph = im.resize((1172, 938), Image.LANCZOS)
else: ph = im.transform((1172, 938), Image.EXTENT, (q["x0"], q["y0"], q["x0"] + q["w"], q["y0"] + H), Image.BICUBIC)
if "g" in Q:
    import numpy as np
    a = np.asarray(ph) / 255.; lo, hi = np.percentile(a, 1), np.percentile(a, 98.5); ph = Image.fromarray((255 * np.clip((a - lo * .8) / (hi - lo * .8), 0, 1) ** float(Q["g"])).astype("uint8"))
L = [ph] + [Image.open(d + "/r_%s.png" % v).convert("RGB") for d in dos]
if "cadre" in Q: c = [int(x) for x in Q["cadre"].split(",")]; L = [i.crop(c) for i in L]
t = float(Q.get("k", 1)); L = [i.resize((int(i.width * t), int(i.height * t)), Image.LANCZOS) for i in L]
o = Image.new("RGB", (sum(i.width + 8 for i in L), L[0].height), (255, 0, 255)); x = 0
for i in L: o.paste(i, (x, 0)); x += i.width + 8
o.save(out); print(out, o.size)
