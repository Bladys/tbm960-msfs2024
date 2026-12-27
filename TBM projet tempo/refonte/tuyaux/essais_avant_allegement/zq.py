"""zq.py sortie vue x0 y0 x1 y1 zoom [vue x0 y0 x1 y1 zoom ...] : zooms quadrilles, 10 px par trait fin, chiffres tous les 50 (ou 20)"""
import sys
from PIL import Image, ImageDraw
a = sys.argv[2:]; L = []
while a:
    v, x0, y0, x1, y1 = a[0], *map(int, a[1:5]); z = float(a[5]); a = a[6:]
    i = Image.open("refonte/outils/video_moteur/v%s.png" % v).convert("RGB").crop((x0, y0, x1, y1)); i = i.resize((int(i.width * z), int(i.height * z)), Image.LANCZOS); d = ImageDraw.Draw(i, "RGBA"); p = 20 if z >= 3 else 50
    for x in range((x0 // p + 1) * p, x1, p): d.line([((x - x0) * z, 0), ((x - x0) * z, i.height)], fill=(0, 255, 255, 90)); d.text(((x - x0) * z + 2, 1), str(x), fill=(255, 255, 0, 255))
    for y in range((y0 // p + 1) * p, y1, p): d.line([(0, (y - y0) * z), (i.width, (y - y0) * z)], fill=(255, 0, 255, 90)); d.text((1, (y - y0) * z + 1), str(y), fill=(255, 255, 0, 255))
    d.text((i.width - 40, i.height - 14), v, fill=(0, 255, 0, 255)); L.append(i)
W = max(i.width for i in L); o = Image.new("RGB", (W, sum(i.height + 4 for i in L)), "white"); y = 0
for i in L: o.paste(i, (0, y)); y += i.height + 4
o.save("refonte/tuyaux/essais/ref/" + sys.argv[1], quality=93); print(o.size)
