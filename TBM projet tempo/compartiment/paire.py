"""Gros plan compare avec graduation en pixels de l'image de la video : python paire.py <dossier> <image> x0 y0 x1 y1 sortie [largeur]"""
import sys
from PIL import Image, ImageDraw
D, im = sys.argv[1:3]; b = [float(v) for v in sys.argv[3:7]]; out = sys.argv[7]; W = int(sys.argv[8]) if len(sys.argv) > 8 else 950
v = Image.open("video/%s.jpg" % im).convert("RGB"); m = Image.open("%s/m_%s.png" % (D, im)).convert("RGB"); k = m.width / v.width
def un(a, box):
    c = a.crop(tuple(int(round(q)) for q in box)); h = int(W * (b[3] - b[1]) / (b[2] - b[0])); c = c.resize((W, h), Image.LANCZOS); d = ImageDraw.Draw(c); e = W / (b[2] - b[0]); pas = 10 if b[2] - b[0] < 250 else 20 if b[2] - b[0] < 500 else 50
    x = (int(b[0]) // pas + 1) * pas
    while x < b[2]:
        X = (x - b[0]) * e; d.line([(X, 0), (X, 8 if x % (5 * pas) else 16)], fill=(255, 0, 255), width=1)
        if x % (2 * pas) == 0: d.text((X + 2, 8), str(x), fill=(255, 0, 255))
        x += pas
    y = (int(b[1]) // pas + 1) * pas
    while y < b[3]:
        Y = (y - b[1]) * e; d.line([(0, Y), (8 if y % (5 * pas) else 16, Y)], fill=(255, 0, 255), width=1)
        if y % (2 * pas) == 0: d.text((10, Y - 5), str(y), fill=(255, 0, 255))
        y += pas
    return c
a, c = un(v, b), un(m, [q * k for q in b]); o = Image.new("RGB", (2 * W + 6, a.height), "white"); o.paste(a, (0, 0)); o.paste(c, (W + 6, 0)); o.save(out, quality=92); print(out, o.size)
