"""assemble des images en planche : planche.py sortie.png colonnes image...  (reduit a 640 px de large)"""
import sys; from PIL import Image, ImageDraw, ImageFont; import os
s, n, F = sys.argv[1], int(sys.argv[2]), sys.argv[3:]; I = [Image.open(f).convert("RGB") for f in F]; w = 640; I = [i.resize((w, round(i.height * w / i.width))) for i in I]; h = max(i.height for i in I); P = Image.new("RGB", (w * n, h * ((len(I) + n - 1) // n)), (40, 40, 40)); d = ImageDraw.Draw(P); f = ImageFont.truetype("C:/Windows/Fonts/bahnschrift.ttf", 22)
for k, i in enumerate(I): x, y = w * (k % n), h * (k // n); P.paste(i, (x, y)); d.text((x + 10, y + 8), os.path.splitext(os.path.basename(F[k]))[0], font=f, fill=(255, 255, 255))
P.save(s); print(s, P.size)
