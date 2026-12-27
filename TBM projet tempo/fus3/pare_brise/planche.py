"""python planche.py sortie.jpg largeur image[:x0,y0,x1,y1] ... : assemble des images cote a cote (hauteur commune), recadrage facultatif en pixels"""
import sys
from PIL import Image
out, L, F = sys.argv[1], int(sys.argv[2]), sys.argv[3:]; I = []
for f in F:
    p = f.rsplit("@", 1); im = Image.open(p[0]).convert("RGB")
    if len(p) > 1: im = im.crop([int(v) for v in p[1].split(",")])
    I.append(im)
n = 3 if len(I) in (3, 5, 6, 9) else 2 if len(I) != 1 else 1; w = L // n; R = []
for i in range(0, len(I), n):
    r = [im.resize((w, int(im.height * w / im.width)), Image.LANCZOS) for im in I[i:i + n]]; h = max(x.height for x in r); z = Image.new("RGB", (L, h + 4)); [z.paste(x, (j * w, 0)) for j, x in enumerate(r)]; R.append(z)
z = Image.new("RGB", (L, sum(r.height for r in R))); y = 0
for r in R: z.paste(r, (0, y)); y += r.height
z.save(out, quality=90); print(out, z.size)
