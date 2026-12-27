# grille.py sortie.jpg photo x0 y0 x1 y1 echelle pas : detail d'une photo de train/photos avec une grille en pixels d'origine
import sys
from PIL import Image, ImageDraw
T = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/"; s, n = sys.argv[1:3]; x0, y0, x1, y1 = map(int, sys.argv[3:7]); k = float(sys.argv[7]); pas = int(sys.argv[8])
p = Image.open(T + "photos/" + n + ".jpg").convert("RGB").crop((x0, y0, x1, y1)); p = p.resize((int(p.width * k), int(p.height * k)), Image.BICUBIC); d = ImageDraw.Draw(p)
for x in range((x0 // pas + 1) * pas, x1, pas): d.line([((x - x0) * k, 0), ((x - x0) * k, p.height)], fill=(0, 190, 190), width=1); d.text(((x - x0) * k + 2, 2), str(x), fill=(220, 0, 0))
for y in range((y0 // pas + 1) * pas, y1, pas): d.line([(0, (y - y0) * k), (p.width, (y - y0) * k)], fill=(0, 190, 190), width=1); d.text((2, (y - y0) * k + 2), str(y), fill=(220, 0, 0))
p.save(T + "travail/bas/" + s, quality=93); print(p.size)
