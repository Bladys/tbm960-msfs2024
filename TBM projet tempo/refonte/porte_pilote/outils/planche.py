# colle plusieurs images en une planche : planche.py sortie.jpg largeur_case colonnes img1 img2 ... (titre = nom du fichier)
import sys, os
from PIL import Image, ImageDraw, ImageFont
s, w, c, F = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4:]; I = [Image.open(f).convert("RGB") for f in F]; I = [i.resize((w, round(i.height * w / i.width)), Image.LANCZOS) for i in I]
f = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 15); R = [I[k:k + c] for k in range(0, len(I), c)]; H = [max(i.height for i in r) + 20 for r in R]; O = Image.new("RGB", (w * c + 6 * (c - 1), sum(H)), (24, 24, 24)); d = ImageDraw.Draw(O); y = 0; n = 0
for r, h in zip(R, H):
    for k, i in enumerate(r): O.paste(i, (k * (w + 6), y + 20)); d.text((k * (w + 6) + 4, y + 2), os.path.splitext(os.path.basename(F[n]))[0], fill=(255, 255, 255), font=f); n += 1
    y += h
O.save(s, quality=92); print(O.size)
