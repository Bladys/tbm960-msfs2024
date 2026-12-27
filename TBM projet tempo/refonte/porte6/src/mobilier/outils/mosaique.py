# mosaique.py <sortie> <colonnes> <largeur> <image> [...]   images accolees, pour juger d'un coup d'oeil
import sys
from PIL import Image
s, c, l = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); I = []
for f in sys.argv[4:]:
    f, _, b = f.partition("@"); im = Image.open(f).convert("RGB")
    if b: x = [float(v) for v in b.split(",")]; w, h = im.size; im = im.crop((int(x[0]*w), int(x[1]*h), int(x[2]*w), int(x[3]*h)))
    I.append(im.resize((l, round(im.size[1]*l/im.size[0])), Image.LANCZOS))
R = [I[i:i+c] for i in range(0, len(I), c)]; H = [max(i.size[1] for i in r) for r in R]; M = Image.new("RGB", (c*l, sum(H)), (30,30,30)); y = 0
for r, h in zip(R, H):
    for k, i in enumerate(r): M.paste(i, (k*l, y))
    y += h
M.save(s, quality=88)
