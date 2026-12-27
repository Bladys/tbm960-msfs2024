# contours a plat (developpement du bord dans son plan tangent, vu de face) : actuel et essais
import sys, json; sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/ailerons2/outils")
import numpy as np
from mes_fen import M, T, U, PH, proj, densifie
from cale_fen import rayons
from PIL import Image, ImageDraw
L = [("actuel", densifie(M.FEN, .12), (0, 90, 220))] + [(f, np.array(json.load(open(U + "outils/fen_plan_%s.json" % f))["P"]), c) for f, c in (("1.0", (220, 0, 0)), ("2.5", (0, 140, 0)))]
im = Image.new("RGB", (1500, 1500), "white"); d = ImageDraw.Draw(im); k = 120
for n, P, c in L: q = [(80 + (a - 234.4) * k, 620 + b * k) for a, b in P]; d.line(q + q[:1], fill=c, width=3); r = rayons(P); i0 = np.arange(len(P)); d.line([(60 + 1400 * i / len(P), 1350 - 90 * x) for i, x in zip(i0, r)], fill=c, width=2)
d.line([(60, 1350), (1460, 1350)], fill=(120, 120, 120)); d.line([(60, 1260), (1460, 1260)], fill=(200, 200, 200)); C = M.COUV; q = [(80 + (a - 234.4) * k, 620 + b * k) for a, b in C]; d.line(q + q[:1], fill=(150, 150, 150)); im.save(U + "vues/fen_plan2.png")
