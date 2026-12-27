import sys, json; from PIL import Image, ImageDraw, ImageEnhance; import numpy as np
U = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/ailerons2/"; R = json.load(open(U + "outils/fen_releve.json"))
im = Image.open("H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/equipements/n2pd_930_left_lamp_bay_1920.jpg").convert("RGB"); P = []
for (x0, y0, x1, y1) in ((540, 470, 900, 650), (1350, 470, 1560, 760), (430, 650, 760, 860)):
    k = 4; v = im.crop((x0, y0, x1, y1)).resize(((x1 - x0) * k, (y1 - y0) * k), Image.LANCZOS); w = v.copy(); d = ImageDraw.Draw(w)
    for K, col in (("I", (0, 160, 255)), ("Y", (255, 0, 0))): q = [((a - x0) * k, (b - y0) * k) for a, b in R["n2pd"][K]]; d.line(q + q[:1], fill=col, width=1)
    P += [v, w]
W = max(p.width for p in P); H = sum(p.height + 6 for p in P); S = Image.new("RGB", (W, H), (255, 0, 255)); y = 0
for p in P: S.paste(p, (0, y)); y += p.height + 6
S.save(U + "vues/fen_zoom.png"); print(S.size)
