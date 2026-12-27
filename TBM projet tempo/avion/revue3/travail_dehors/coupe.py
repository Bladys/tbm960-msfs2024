# planche de recadrages : nom.png:x0:y0:x1:y1[:zoom] ...
import sys, os
from PIL import Image, ImageDraw
D = os.path.dirname(os.path.abspath(__file__)); sortie = sys.argv[1]; L = []
for q in sys.argv[2:]:
    p = q.split("|"); im = Image.open(p[0] if os.path.isabs(p[0]) else D + "/" + p[0]).convert("RGB"); x0, y0, x1, y1 = map(int, p[1].split(",")); z = float(p[2]) if len(p) > 2 else 2.0
    c = im.crop((x0, y0, x1, y1)); c = c.resize((int(c.width * z), int(c.height * z)), Image.LANCZOS if z < 1 else Image.BICUBIC); ImageDraw.Draw(c).text((4, 4), "%s %s" % (os.path.basename(p[0]), p[1]), fill=(255, 0, 255)); L.append(c)
# rangement en lignes de 1900 px au plus
R, l, w = [], [], 0
for c in L:
    if w + c.width > 1900 and l: R.append(l); l, w = [], 0
    l.append(c); w += c.width + 6
R.append(l); W_ = max(sum(c.width + 6 for c in l) for l in R); H_ = sum(max(c.height for c in l) + 6 for l in R); o = Image.new("RGB", (W_, H_), (255, 255, 255)); y = 0
for l in R:
    x = 0
    for c in l: o.paste(c, (x, y)); x += c.width + 6
    y += max(c.height for c in l) + 6
o.save(D + "/" + sortie, quality=92); print(o.size)
