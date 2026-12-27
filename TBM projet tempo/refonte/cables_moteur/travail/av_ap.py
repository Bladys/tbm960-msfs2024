"""av_ap.py <dossier avant> <dossier apres> <sortie.jpg> <largeur> vue vue ... : avant a gauche, apres a droite"""
import sys
from PIL import Image, ImageDraw, ImageFont
A, B, S, W = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]); f = ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf", 20); L = []
for v in sys.argv[5:]:
    r = [Image.open("%s/%s.png" % (d, v)).convert("RGB") for d in (A, B)]; r = [i.resize((W, round(i.height * W / i.width)), Image.LANCZOS) for i in r]; o = Image.new("RGB", (2 * W + 8, r[0].height + 28), "white"); d = ImageDraw.Draw(o)
    for k, i in enumerate(r): o.paste(i, (k * (W + 8), 28)); d.text((k * (W + 8) + 6, 1), ("avant : " if k == 0 else "apres : ") + v, fill="black", font=f)
    L.append(o)
o = Image.new("RGB", (L[0].width, sum(i.height + 6 for i in L)), "white"); y = 0
for i in L: o.paste(i, (0, y)); y += i.height + 6
o.save(S, quality=90); print(S, o.size)
