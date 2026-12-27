# -*- coding: utf-8 -*-
"""mosaique.py sortie colonnes largeur image1 image2 ... : planche de controle."""
import sys, os
from PIL import Image, ImageDraw
S, c, l = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); L = [Image.open(f).convert("RGB") for f in sys.argv[4:]]; N = [os.path.basename(f)[:-4] for f in sys.argv[4:]]
L = [i.resize((l, round(i.height * l / i.width)), Image.LANCZOS) for i in L]; h = max(i.height for i in L); o = Image.new("RGB", (c * (l + 6) - 6, -(-len(L) // c) * (h + 6) - 6)); d = ImageDraw.Draw(o)
for k, i in enumerate(L): p = (k % c * (l + 6), k // c * (h + 6)); o.paste(i, p); d.text((p[0] + 6, p[1] + 4), N[k], fill=(255, 220, 0))
o.save(S, quality=91); print(S, o.size)
