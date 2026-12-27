"""detail.py <sortie.jpg> <largeur> img;x0;y0;x1;y1[;titre] ... (fractions) : montage de recadrages cote a cote"""
import sys
from PIL import Image, ImageDraw, ImageFont
f = ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf", 16); W = int(sys.argv[2]); L = []
for a in sys.argv[3:]:
    q = a.split(";"); im = Image.open(q[0]).convert("RGB"); w, h = im.size; x0, y0, x1, y1 = (float(v) for v in q[1:5]); im = im.crop((int(x0 * w), int(y0 * h), int(x1 * w), int(y1 * h))); im = im.resize((W, round(im.height * W / im.width)), Image.LANCZOS); o = Image.new("RGB", (W, im.height + 20), "white"); o.paste(im, (0, 20)); ImageDraw.Draw(o).text((3, 0), q[5] if len(q) > 5 else q[0].split("/")[-1], fill="black", font=f); L.append(o)
n = 2 if len(L) in (2, 4) else 3; R = [L[i:i + n] for i in range(0, len(L), n)]; H = sum(max(i.height for i in r) + 4 for r in R); o = Image.new("RGB", (n * (W + 4), H), "white"); y = 0
for r in R:
    for k, i in enumerate(r): o.paste(i, (k * (W + 4), y))
    y += max(i.height for i in r) + 4
o.save(sys.argv[1], quality=92); print(sys.argv[1], o.size)
