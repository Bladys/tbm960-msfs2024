# assemble.py <sortie> <colonnes> <largeur> image image ... : planche avec les noms
import sys, os
from PIL import Image, ImageDraw
s, c, w = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); L = [(os.path.basename(f), Image.open(f).convert("RGB")) for f in sys.argv[4:]]; L = [(n, i.resize((w, int(i.height * w / i.width)), Image.LANCZOS)) for n, i in L]
h = max(i.height for _, i in L); r = -(-len(L) // c); O = Image.new("RGB", (c * w, r * h)); d = ImageDraw.Draw(O)
for k, (n, i) in enumerate(L): p = (k % c * w, k // c * h); O.paste(i, p); d.text((p[0] + 6, p[1] + 4), n, fill=(255, 0, 0))
O.save(s, quality=90); print(O.size)
