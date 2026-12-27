# -*- coding: utf-8 -*-
"""trace(vue, cadre, k, courbes, sortie) : photo agrandie + courbes 3D (points T) projetees ; courbes = [(points, groupe, couleur)]"""
import sys, json
sys.dont_write_bytecode = True; sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/travail/bas")
import mes as m, numpy as np, math
from PIL import Image, ImageDraw, ImageFont
m.VUES.update(json.load(open(m.TR + "/travail/bas/vues_plus.json")))
K = m.K; F = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 13)
def cercle(Y, r, x=0, z=0, a0=0, a1=360, n=90): t = np.radians(np.linspace(a0, a1, n)); return np.stack([x + r * np.sin(t), np.full(n, Y), z + r * np.cos(t)], 1)      # 0 = avant
def cerclex(X, y, z, r, n=60): t = np.radians(np.linspace(0, 360, n)); return np.stack([np.full(n, X), y + r * np.sin(t), z + r * np.cos(t)], 1)
def seg(a, b, n=20): return np.array(a, float) + (np.array(b, float) - np.array(a, float)) * np.linspace(0, 1, n)[:, None]
def trace(v, b, k, C, s, comp=None):
    q = m.VUES[v]; c0 = m.CAMS[q["photo"]].get("compression", 0.)
    if comp is not None: m.CAMS[q["photo"]]["compression"] = comp; m._M.clear()
    im = Image.open(m.TR + "/" + q["fichier"]).convert("RGB").crop([int(x) for x in b]); im = im.resize((int(im.width * k), int(im.height * k)), Image.LANCZOS); M = 34; o = Image.new("RGB", (im.width + M, im.height + M), "white"); o.paste(im, (M, M)); d = ImageDraw.Draw(o); pas = 20 if k >= 2 else 50
    for x in range(int(np.ceil(b[0] / pas)) * pas, int(b[2]) + 1, pas): X = M + (x - b[0]) * k; d.line((X, M - 6, X, M), fill="black"); d.text((X, 10), str(x), font=F, fill="black", anchor="mm")
    for y in range(int(np.ceil(b[1] / pas)) * pas, int(b[3]) + 1, pas): Y = M + (y - b[1]) * k; d.line((M - 6, Y, M, Y), fill="black"); d.text((14, Y), str(y), font=F, fill="black", anchor="mm")
    for P, g, coul in C:
        p = (m.proj(v, P, g) - np.array(b[:2])) * k + M; d.line([tuple(x) for x in p], fill=coul, width=2)
    o.save(s, quality=92); print(s, o.size)
    if comp is not None: m.CAMS[q["photo"]]["compression"] = c0; m._M.clear()
