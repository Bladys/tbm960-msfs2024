import sys
from PIL import Image, ImageDraw
D = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/corr/portes/img/"
sortie, larg, col, noms = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4:]
I = []
for n in noms:
    im = Image.open(D + n + ".png").convert("RGB"); im = im.resize((larg, int(im.height * larg / im.width)), Image.LANCZOS); ImageDraw.Draw(im).text((6, 6), n, fill=(255, 60, 60)); I.append(im)
h = max(i.height for i in I); l = (len(I) + col - 1) // col; P = Image.new("RGB", (col * larg, l * h))
for k, i in enumerate(I): P.paste(i, ((k % col) * larg, (k // col) * h))
P.save(D + sortie, quality=92)
