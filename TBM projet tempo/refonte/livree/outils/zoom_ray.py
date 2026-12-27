import numpy as np
from PIL import Image, ImageDraw
import avion as A
D = A.ANCIEN + "/archive/Raystudio-TBM960-Black-Edition/02_Textures_4K/"
for f, b, s in (("01_Fuselage_gauche.png", (880, 2230, 1430, 2300), "g"), ("02_Fuselage_droit.png", (2680, 2195, 3240, 2275), "d")):
    i = Image.open(D + f).convert("RGB").crop(b); k = 1500 / i.size[0]; j = i.resize((1500, round(i.size[1] * k)), Image.BICUBIC); d = ImageDraw.Draw(j)
    for x in range(0, 1500, 50): d.line((x, 0, x, 8 if x % 100 else 16), fill=(90, 200, 90))
    for x in range(0, 1500, 100): d.text((x + 2, 14), str(x), fill=(90, 200, 90))
    for y in range(0, j.size[1], 20): d.line((0, y, 6 if y % 100 else 14, y), fill=(90, 200, 90))
    j.save(A.TRAVAIL + "/ray_zoom_%s.png" % s); print(j.size)
