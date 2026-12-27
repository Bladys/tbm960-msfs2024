# -*- coding: utf-8 -*-
"""loupe.py <sortie> <vue> x0,y0,x1,y1 (pixels de la vue) [agrandissement] [groupe:axe=val:pas]  : zoom avec regle en pixels de la vue et, si demande, quadrillage du plan T"""
import sys, json
sys.dont_write_bytecode = True; sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/travail/bas")
import mes as m, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageEnhance
m.VUES.update(json.load(open(m.TR + "/travail/bas/vues_plus.json")))
s, v = sys.argv[1:3]; b = [float(x) for x in sys.argv[3].split(",")]; k = float(sys.argv[4]) if len(sys.argv) > 4 else 2; q = m.VUES[v]
im = Image.open(m.TR + "/" + q["fichier"]).convert("RGB").crop([int(x) for x in b]); im = im.resize((int(im.width * k), int(im.height * k)), Image.LANCZOS)
f = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 13); M = 34; o = Image.new("RGB", (im.width + M, im.height + M), "white"); o.paste(im, (M, M)); d = ImageDraw.Draw(o)
pas = 20 if k >= 2 else 50
for x in range(int(np.ceil(b[0] / pas)) * pas, int(b[2]) + 1, pas):
    X = M + (x - b[0]) * k; d.line((X, M - 6, X, M), fill="black"); d.text((X, 10), str(x), font=f, fill="black", anchor="mm")
for y in range(int(np.ceil(b[1] / pas)) * pas, int(b[3]) + 1, pas):
    Y = M + (y - b[1]) * k; d.line((M - 6, Y, M, Y), fill="black"); d.text((14, Y), str(y), font=f, fill="black", anchor="mm")
for a, coul in zip(sys.argv[5:], ("#ff00ff", "#00d0ff", "#ffd000", "#00ff40")):
    g, pl, pg = a.split(":"); ax, val = pl.split("="); ax = "XYZ".index(ax); val = float(val); pg = float(pg); L = [i for i in range(3) if i != ax]
    P = np.array([m.plan(v, (x, y), ax, val, g) for x in b[0::2] for y in b[1::2]]); lo, hi = P.min(0), P.max(0)
    for i, j in (L, L[::-1]):
        for c in np.arange(np.ceil(lo[i] / pg) * pg, hi[i], pg):
            t = np.linspace(lo[j], hi[j], 40); W = np.zeros((40, 3)); W[:, ax] = val; W[:, i] = c; W[:, j] = t; p = (m.proj(v, W, g) - b[:2]) * k + M; p = [tuple(x) for x in p if M <= x[0] <= o.width and M <= x[1] <= o.height]
            if len(p) > 1:
                d.line(p, fill=coul, width=2 if abs(c - round(c)) < 1e-6 else 1); d.text(p[len(p) // 2 if i == L[0] else 2], "%s%.4g" % ("XYZ"[i], c), font=f, fill=coul)
o.save(s, quality=92); print(s, o.size)
