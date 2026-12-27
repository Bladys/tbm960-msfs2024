"""python zoomod.py suffixe k gamma x0 y0 x1 y1 sortie ho|dh : photo et rendu agrandis avec graduations (px de cho / cdh)"""
import sys
from PIL import Image, ImageDraw
from commun import ZOOM, W
V = W + "/fuselage/travail/porte_pilote/vues/"; suf, k, g = sys.argv[1].strip("-"), float(sys.argv[2]), float(sys.argv[3]); c = tuple(int(v) for v in sys.argv[4:8]); z = sys.argv[9]
B = Image.open(V + "v%s%s.png" % (z, suf)).convert("RGB"); A = Image.open(ZOOM[z][1]).convert("RGB").crop((0, 0, *B.size)); w, h = int((c[2] - c[0]) * k), int((c[3] - c[1]) * k); o = Image.new("RGB", (2 * w + 6, h), "red"); D = ImageDraw.Draw(o)
for i, im in enumerate((A, B)):
    o.paste(im.crop(c).resize((w, h), 3).point(lambda v: int(255 * (v / 255) ** g)), (i * (w + 6), 0))
    for x in range((c[0] // 10 + 1) * 10, c[2], 10): X = i * (w + 6) + (x - c[0]) * k; D.line([(X, 0), (X, 12 if x % 50 == 0 else 6)], fill="red"); (x % 50 == 0) and D.text((X + 2, 10), str(x), fill="red")
    for y in range((c[1] // 10 + 1) * 10, c[3], 10): Y = (y - c[1]) * k; D.line([(i * (w + 6), Y), (i * (w + 6) + (12 if y % 50 == 0 else 6), Y)], fill="red"); (y % 50 == 0) and D.text((i * (w + 6) + 13, Y - 5), str(y), fill="red")
o.save(V + sys.argv[8], quality=92); print(o.size)
