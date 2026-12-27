# Mesure sur la figure du manuel (p. pdf 296) la loi VR = f(masse) : repere les graduations verticales
import pymupdf, numpy as np
doc = pymupdf.open("H:/TBM 980/TBM 960/TBM projet tempo/refs/pim960/pim960.pdf"); pg = doc[295]
for w in pg.get_text("words"):
    x0, y0, x1, y1, t = w[:5]
    if 440 > y0 > 260: print(round((x0 + x1) / 2, 2), round(y0, 1), t)
n = 0
for d in pg.get_drawings():
    r = d["rect"]
    if 260 < r.y0 < 440 and r.width < 3 and 1 < r.height < 25: print("trait", round((r.x0 + r.x1) / 2, 2), round(r.y0, 1), round(r.y1, 1)); n += 1
print("traits", n, "images", [(i[0], pg.get_image_rects(i[0])) for i in pg.get_images()])
