# planche.py <sortie> <colonnes> <largeur> images...
import sys
from PIL import Image, ImageDraw
D = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/corr/queue/img/"; n = int(sys.argv[2]); W = int(sys.argv[3]); L = sys.argv[4:]; I = [Image.open(x if ":" in x else D + x).convert("RGB") for x in L]; I = [i.resize((W, int(i.size[1] * W / i.size[0])), Image.LANCZOS) for i in I]; H = [max(i.size[1] for i in I[k:k + n]) + 20 for k in range(0, len(I), n)]
P = Image.new("RGB", (n * (W + 6), sum(H)), (30, 30, 30)); d = ImageDraw.Draw(P); y = 0
for r, h in enumerate(H):
    for c, i in enumerate(I[r * n:r * n + n]): P.paste(i, (c * (W + 6), y + 18)); d.text((c * (W + 6) + 4, y + 3), L[r * n + c].split("/")[-1], fill=(255, 255, 0))
    y += h
P.save(D + sys.argv[1]); print(P.size)
