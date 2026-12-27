# grille2.py sortie.jpg vue x0 y0 x1 y1 echelle pas [gamma] : detail d'une vue calee (repere du cadre 1172 x 938), avec grille
import sys, json
from PIL import Image, ImageDraw
T = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/"; V = json.load(open(T + "travail/bas/vues_bas.json")); s, n = sys.argv[1:3]; x0, y0, x1, y1 = map(int, sys.argv[3:7]); k = float(sys.argv[7]); pas = int(sys.argv[8]); g = float(sys.argv[9]) if len(sys.argv) > 9 else 1
p = Image.open(T + V[n]["fichier"]).convert("RGB"); print(p.size); p = p.resize((1172, 938), Image.LANCZOS) if p.width != 1172 else p; p = p.crop((x0, y0, x1, y1)); p = p.resize((int(p.width * k), int(p.height * k)), Image.BICUBIC); p = p.point([min(255, int(255 * (i / 255) ** g)) for i in range(256)] * 3); d = ImageDraw.Draw(p)
for x in range((x0 // pas + 1) * pas, x1, pas): d.line([((x - x0) * k, 0), ((x - x0) * k, p.height)], fill=(0, 190, 190), width=1); d.text(((x - x0) * k + 2, 2), str(x), fill=(255, 255, 0))
for y in range((y0 // pas + 1) * pas, y1, pas): d.line([(0, (y - y0) * k), (p.width, (y - y0) * k)], fill=(0, 190, 190), width=1); d.text((2, (y - y0) * k + 2), str(y), fill=(255, 255, 0))
p.save(T + "travail/bas/" + s, quality=93); print(p.size)
