import sys; sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/travail/bas"); from rayon import *
from PIL import Image
T = W
def crop(f, x0, y0, x1, y1, L, g=1.0):
    p = Image.open(f).convert("RGB"); a = p.crop((int(x0 * p.width), int(y0 * p.height), int(x1 * p.width), int(y1 * p.height))); k = L / a.width; a = a.resize((L, int(a.height * k)), Image.BICUBIC); print(f[-14:], p.size, a.size)
    return a.point([min(255, int(255 * (i / 255) ** g)) for i in range(256)] * 3) if g != 1 else a
P = T + "photos/"
L = [crop(T + V["6prd11_f"]["fichier"], .55, .30, 1.0, .85, 760, 1.3), crop(P + "bjjwz7.jpg", .05, .40, .55, .90, 760), crop(P + "dkcvzd.jpg", .25, .45, .55, .90, 760), crop(P + "lbttg3.jpg", .25, .75, .95, 1.0, 760)]
o = Image.new("RGB", (1528, max(L[0].height, L[1].height) + max(L[2].height, L[3].height) + 8), "white"); o.paste(L[0], (0, 0)); o.paste(L[1], (768, 0)); y = max(L[0].height, L[1].height) + 8; o.paste(L[2], (0, y)); o.paste(L[3], (768, y)); o.save(B + "z31.jpg", quality=92); print(o.size)
