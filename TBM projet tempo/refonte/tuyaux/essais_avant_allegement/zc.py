"""zc.py sortie gamma vue x0 y0 x1 y1 zoom ... : zooms eclaircis et quadrilles, ranges par deux"""
import sys
from PIL import Image, ImageDraw
import numpy as np
a = sys.argv[3:]; g = float(sys.argv[2]); L = []
while a:
    v, x0, y0, x1, y1 = a[0], *map(int, a[1:5]); z = float(a[5]); a = a[6:]
    i = Image.open("refonte/outils/video_moteur/v%s.png" % v).convert("RGB").crop((x0, y0, x1, y1)); i = i.resize((int(i.width * z), int(i.height * z)), Image.LANCZOS); i = Image.fromarray((255 * (np.asarray(i) / 255.0) ** g).clip(0, 255).astype(np.uint8)); d = ImageDraw.Draw(i, "RGBA"); p = 20
    for x in range((x0 // p + 1) * p, x1, p): d.line([((x - x0) * z, 0), ((x - x0) * z, i.height)], fill=(0, 255, 255, 80)); d.text(((x - x0) * z + 2, 1), str(x), fill=(255, 0, 0, 255))
    for y in range((y0 // p + 1) * p, y1, p): d.line([(0, (y - y0) * z), (i.width, (y - y0) * z)], fill=(255, 0, 255, 80)); d.text((1, (y - y0) * z + 1), str(y), fill=(255, 0, 0, 255))
    d.text((i.width - 40, i.height - 14), v, fill=(255, 0, 0, 255)); L.append(i)
R = [L[k:k + 2] for k in range(0, len(L), 2)]; W = max(sum(i.width + 6 for i in r) for r in R); H = sum(max(i.height for i in r) + 6 for r in R); o = Image.new("RGB", (W, H), "white"); y = 0
for r in R:
    x = 0
    for i in r: o.paste(i, (x, y)); x += i.width + 6
    y += max(i.height for i in r) + 6
o.save("refonte/tuyaux/essais/ref/" + sys.argv[1], quality=93); print(o.size)
