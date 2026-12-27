import sys, os
from PIL import Image, ImageDraw
# mosaique.py sortie.jpg colonnes largeur image...
o, n, w = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); fs = sys.argv[4:]; T = []
for f in fs:
    i = Image.open(f).convert("RGB"); i = i.resize((w, round(i.height * w / i.width)), Image.LANCZOS); ImageDraw.Draw(i).text((6, 6), os.path.basename(f), fill=(255, 60, 200)); T.append(i)
h = max(i.height for i in T); r = -(-len(T) // n); M = Image.new("RGB", (n * w, r * h))
for k, i in enumerate(T): M.paste(i, (k % n * w, k // n * h))
M.save(o, quality=88)
