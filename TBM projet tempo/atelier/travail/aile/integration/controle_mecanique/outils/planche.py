# planche : assemble des images en grille, réduites
import sys
from PIL import Image, ImageDraw
sortie, col, l = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); F = sys.argv[4:]; I = [Image.open(f).convert("RGB") for f in F]; h = max(int(i.height * l / i.width) for i in I); n = (len(I) + col - 1) // col; P = Image.new("RGB", (col * l, n * (h + 18)), (20, 20, 20)); D = ImageDraw.Draw(P)
import os
for k, (f, i) in enumerate(zip(F, I)):
    x, y = (k % col) * l, (k // col) * (h + 18); P.paste(i.resize((l, int(i.height * l / i.width)), Image.LANCZOS), (x, y + 18)); D.text((x + 4, y + 3), os.path.basename(f), fill=(255, 255, 0))
P.save(sortie, quality=90)
