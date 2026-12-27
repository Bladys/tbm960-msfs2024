"""paire.py sortie.jpg vue rendu.png x0 y0 x1 y1 [zoom] : meme cadre (pixels de la photo) dans la photo et dans le rendu, cote a cote"""
import sys
from PIL import Image, ImageDraw
out, v, r = sys.argv[1:4]; x0, y0, x1, y1 = map(int, sys.argv[4:8]); z = float(sys.argv[8]) if len(sys.argv) > 8 else 2.0
a = Image.open("refonte/outils/video_moteur/v%s.png" % v).convert("RGB"); b = Image.open(r).convert("RGB"); k = b.width / a.width
A = a.crop((x0, y0, x1, y1)).resize((round((x1 - x0) * z), round((y1 - y0) * z)), Image.LANCZOS); B = b.crop(tuple(round(c * k) for c in (x0, y0, x1, y1))).resize(A.size, Image.LANCZOS)
o = Image.new("RGB", (A.width * 2 + 8, A.height), "white"); o.paste(A, (0, 0)); o.paste(B, (A.width + 8, 0)); o.save(out, quality=93); print(o.size, "k=%.3f" % k)
