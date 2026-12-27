# loupe.py <photo> <sortie> <x0> <y0> <x1> <y1> <largeur> <pas> : decoupe avec quadrillage en pixels de la photo d'origine
import sys
from PIL import Image, ImageDraw, ImageFont, ImageOps
Image.MAX_IMAGE_PIXELS = None
P, O = sys.argv[1:3]; x0, y0, x1, y1, w, pas = map(int, sys.argv[3:9])
im = ImageOps.exif_transpose(Image.open(P)).convert("RGB"); x1 = min(x1, im.width); y1 = min(y1, im.height)
k = w / (x1 - x0); c = im.crop((x0, y0, x1, y1)).resize((w, int((y1 - y0) * k)), Image.LANCZOS)
g = Image.new("RGBA", c.size, (0, 0, 0, 0)); d = ImageDraw.Draw(g); f = ImageFont.load_default(13)
for X in range((x0 // pas + 1) * pas, x1, pas):
    u = (X - x0) * k; d.line((u, 0, u, c.height), fill=(0, 255, 0, 110)); d.text((u + 2, 1), str(X), fill=(255, 255, 0, 255), font=f, stroke_width=2, stroke_fill=(0, 0, 0, 255))
for Y in range((y0 // pas + 1) * pas, y1, pas):
    v = (Y - y0) * k; d.line((0, v, c.width, v), fill=(0, 255, 0, 110)); d.text((1, v + 1), str(Y), fill=(255, 255, 0, 255), font=f, stroke_width=2, stroke_fill=(0, 0, 0, 255))
Image.alpha_composite(c.convert("RGBA"), g).convert("RGB").save(O, quality=90); print(O, c.size, "echelle %.3f" % k)
