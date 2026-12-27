"""montage.py <sortie.jpg> <colonnes> <largeur vignette> img img ... : planche avec les noms"""
import sys, os
from PIL import Image, ImageDraw, ImageFont
S, C, W = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); L = []; f = ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf", 17)
for p in sys.argv[4:]:
    if not os.path.exists(p): print("absent", p); continue
    im = Image.open(p).convert("RGB"); im = im.resize((W, round(im.height * W / im.width)), Image.LANCZOS); o = Image.new("RGB", (W, im.height + 24), "white"); o.paste(im, (0, 24)); ImageDraw.Draw(o).text((4, 1), os.path.basename(p)[:-4], fill="black", font=f); L.append(o)
h = max(i.height for i in L); n = (len(L) + C - 1) // C; o = Image.new("RGB", (C * (W + 6), n * (h + 6)), "white")
for k, i in enumerate(L): o.paste(i, ((k % C) * (W + 6), (k // C) * (h + 6)))
o.save(S, quality=90); print(S, o.size)
