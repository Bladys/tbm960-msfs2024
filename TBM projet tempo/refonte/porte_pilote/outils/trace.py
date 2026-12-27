# trace les coupes de coupe.py : python trace.py coupe.json image.png [taille]
import sys, json, colorsys
from PIL import Image, ImageDraw, ImageFont
C = json.load(open(sys.argv[1])); W = int(sys.argv[3]) if len(sys.argv) > 3 else 1000; im = Image.new("RGB", ((W + 330) * len(C), W), (250, 250, 250)); d = ImageDraw.Draw(im); f = ImageFont.truetype("arial.ttf", 13)
for i, c in enumerate(C):
    l, x0 = c["l"], i * (W + 330); k = W / l; g = 1.0 if l > 3 else .1 if l < 1 else .5
    j = -int(l / 2 / g)
    while j * g <= l / 2: p = W / 2 + j * g * k; d.line([(x0 + p, 0), (x0 + p, W)], fill=(225, 225, 225)); d.line([(x0, p), (x0 + W, p)], fill=(225, 225, 225)); d.text((x0 + p + 2, W - 16), "%.1f" % (j * g), fill=(150, 150, 150), font=f); j += 1
    for n, nom in enumerate(sorted(c["R"], key=lambda q: -len(c["R"][q]))):
        q = tuple(int(255 * v) for v in colorsys.hsv_to_rgb((n * .381966) % 1, .95, .75 if n % 2 else .5))
        for a, b in c["R"][nom]: d.line([(x0 + W / 2 + a[0] * k, W / 2 - a[1] * k), (x0 + W / 2 + b[0] * k, W / 2 - b[1] * k)], fill=q, width=3)
        d.text((x0 + W + 6, 6 + 17 * n), nom[:46], fill=q, font=f)
im.save(sys.argv[2]); print(im.size)
