# loupe.py image x0,y0,x1,y1 echelle sortie [pas] : agrandit une zone et y trace une regle en pixels de l'image d'origine
import sys
from PIL import Image, ImageDraw, ImageFont
f, z, k, s = sys.argv[1], [float(v) for v in sys.argv[2].split(",")], float(sys.argv[3]), sys.argv[4]; pas = int(sys.argv[5]) if len(sys.argv) > 5 else 20
im = Image.open(f).convert("RGB").crop([int(v) for v in z]); im = im.resize((int(im.width * k), int(im.height * k)), Image.LANCZOS); d = ImageDraw.Draw(im); fo = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 13)
x = (int(z[0]) // pas + 1) * pas
while x < z[2]:
    u = (x - z[0]) * k; d.line([(u, 0), (u, im.height)], fill=(255, 0, 255) if x % (5 * pas) == 0 else (0, 200, 255), width=1); d.text((u + 2, 1), str(x), fill=(255, 255, 0), font=fo); x += pas
y = (int(z[1]) // pas + 1) * pas
while y < z[3]:
    v = (y - z[1]) * k; d.line([(0, v), (im.width, v)], fill=(255, 0, 255) if y % (5 * pas) == 0 else (0, 200, 255), width=1); d.text((1, v + 1), str(y), fill=(255, 255, 0), font=fo); y += pas
im.save(s, quality=92); print(s, im.size)
