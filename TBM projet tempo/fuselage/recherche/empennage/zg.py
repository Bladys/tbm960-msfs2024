"""zoom with a grid labelled in full-picture pixels
usage: zg.py src out x y w h outw step [gamma]"""
import sys
from PIL import Image, ImageDraw, ImageFont
Image.MAX_IMAGE_PIXELS = None
src, out = sys.argv[1:3]
x, y, w, h, outw, step = [int(float(v)) for v in sys.argv[3:9]]
g = float(sys.argv[9]) if len(sys.argv) > 9 else 1.0
im = Image.open(src).convert("RGB").crop((x, y, x + w, y + h))
if g != 1.0:
    im = im.point(lambda v: int(255 * (v / 255.0) ** (1.0 / g)))
s = outw / float(w)
im = im.resize((outw, int(round(h * s))), Image.LANCZOS)
d = ImageDraw.Draw(im, "RGBA")
f = ImageFont.load_default()
gx = (x // step + (1 if x % step else 0)) * step
while gx <= x + w:
    px = (gx - x) * s
    d.line([(px, 0), (px, im.size[1])], fill=(255, 0, 0, 90), width=1)
    d.text((px + 2, 1), str(gx), fill=(255, 255, 0, 255), font=f, stroke_width=2, stroke_fill=(0, 0, 0, 255))
    gx += step
gy = (y // step + (1 if y % step else 0)) * step
while gy <= y + h:
    py = (gy - y) * s
    d.line([(0, py), (im.size[0], py)], fill=(255, 0, 0, 90), width=1)
    d.text((1, py + 1), str(gy), fill=(255, 255, 0, 255), font=f, stroke_width=2, stroke_fill=(0, 0, 0, 255))
    gy += step
im.save(out)
print(im.size, "scale", s)
