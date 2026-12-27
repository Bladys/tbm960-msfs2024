# decoupe agrandie d'une photo avec une grille graduee en pixels de l'original : photo x0 y0 x1 y1 echelle pas sortie
import sys
from PIL import Image, ImageDraw, ImageFont
Image.MAX_IMAGE_PIXELS = None
p, x0, y0, x1, y1, e, pas, out = sys.argv[1], *map(int, sys.argv[2:6]), float(sys.argv[6]), int(sys.argv[7]), sys.argv[8]
im = Image.open(p).convert("RGB").crop((x0, y0, x1, y1)); im = im.resize((int((x1 - x0) * e), int((y1 - y0) * e)), Image.LANCZOS); d = ImageDraw.Draw(im, "RGBA"); f = ImageFont.load_default()
for x in range((x0 + pas - 1) // pas * pas, x1, pas): d.line([((x - x0) * e, 0), ((x - x0) * e, im.height)], fill=(255, 0, 0, 70)); d.text(((x - x0) * e + 2, 1), str(x), fill=(200, 0, 0, 255), font=f)
for y in range((y0 + pas - 1) // pas * pas, y1, pas): d.line([(0, (y - y0) * e), (im.width, (y - y0) * e)], fill=(0, 0, 255, 70)); d.text((1, (y - y0) * e + 1), str(y), fill=(0, 0, 200, 255), font=f)
im.save(out, quality=92); print(out, im.size)
