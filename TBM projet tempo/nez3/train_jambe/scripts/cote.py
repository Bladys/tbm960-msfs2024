"""cote.py <sortie> <larg. de case> "cadre x0,y0,x1,y1 (repere 1172x938)" <etiquette=image> ... : meme cadre de plusieurs images calees sur la meme camera, cote a cote, avec etiquettes."""
import sys
from PIL import Image, ImageDraw, ImageFont
out, w = sys.argv[1], int(sys.argv[2]); b = [float(v) for v in sys.argv[3].split(",")]; h = round(w * (b[3] - b[1]) / (b[2] - b[0])); L = [a.split("=", 1) for a in sys.argv[4:]]
o = Image.new("RGB", (len(L) * w + 8 * (len(L) - 1), h + 26), (20, 20, 20)); d = ImageDraw.Draw(o)
try: F = ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf", 17)
except Exception: F = None
for i, (n, f) in enumerate(L):
    im = Image.open(f).convert("RGB"); k = im.width / 1172; c = im.crop([round(v * k) for v in b]).resize((w, h), Image.LANCZOS); o.paste(c, (i * (w + 8), 26)); d.text((i * (w + 8) + 6, 2), n, fill=(255, 255, 255), font=F)
o.save(out); print(out, o.size)
