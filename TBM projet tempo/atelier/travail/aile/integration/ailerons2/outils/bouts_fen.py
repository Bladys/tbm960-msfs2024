import sys, json; sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/ailerons2/outils")
import numpy as np
from mes_fen import M, U, PH, proj, densifie, FIC
from PIL import Image, ImageDraw
L = [(np.array(json.load(open(U + "outils/%s.json" % f))["P"]), c) for f, c in zip(sys.argv[2:], ((255, 0, 0), (0, 200, 0), (0, 120, 255)))]; V = []
for nom, k, bx in (("hahf651", 14, (2480, 1170, 2560, 1290)), ("n2pd", 3, (1300, 440, 1560, 830)), ("n960dh", 12, (3400, 1310, 3510, 1430)), ("n2pd", 3, (420, 560, 760, 860)), ("n960dh", 12, (3165, 1340, 3290, 1430)), ("hahf651", 14, (2300, 1190, 2390, 1270))):
    x0, y0, x1, y1 = bx; v = Image.open(FIC[nom]).convert("RGB").crop(bx).resize(((x1 - x0) * k, (y1 - y0) * k), Image.LANCZOS); d = ImageDraw.Draw(v)
    for P, c in L: q = [tuple((x - [x0, y0]) * k) for x in proj(PH[nom], M.pt(P[:, 0], P[:, 1]))]; d.line(q + q[:1], fill=c, width=2)
    V.append(v.resize((int(v.width * 900 / v.height), 900)))
S = Image.new("RGB", (max(sum(v.width + 6 for v in V[:3]), sum(v.width + 6 for v in V[3:])), 1806), (255, 0, 255)); x = 0
for v in V[:3]: S.paste(v, (x, 0)); x += v.width + 6
x = 0
for v in V[3:]: S.paste(v, (x, 906)); x += v.width + 6
S.save(U + "vues/" + sys.argv[1]); print(S.size)
