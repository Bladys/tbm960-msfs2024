"""loupe.py <sortie.jpg> <vue> x0 y0 x1 y1 <zoom> [pas grille] [trace=fichier.json] : recadrage en pixels de l'image png, grille graduee"""
import sys, json
from PIL import Image, ImageDraw, ImageFont, ImageEnhance
O = dict(a.split("=", 1) for a in sys.argv[1:] if "=" in a); A = [a for a in sys.argv[1:] if "=" not in a]
S, v = A[0], A[1]; x0, y0, x1, y1 = (int(t) for t in A[2:6]); z = float(A[6]); g = int(A[7]) if len(A) > 7 else 50
im = Image.open("H:/TBM 980/TBM 960/TBM projet tempo/refonte/outils/video_moteur/v%s.png" % v).convert("RGB").crop((x0, y0, x1, y1)); im = im.resize((int(im.width * z), int(im.height * z)), Image.LANCZOS); im = ImageEnhance.Brightness(im).enhance(float(O.get("clair", 1))); d = ImageDraw.Draw(im); f = ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf", 13)
for x in range((x0 // g + 1) * g, x1, g): d.line([((x - x0) * z, 0), ((x - x0) * z, im.height)], fill=(255, 255, 0), width=1) if not O.get("fin") else None; d.text(((x - x0) * z + 2, 0), str(x), fill=(255, 255, 0), font=f)
for y in range((y0 // g + 1) * g, y1, g): d.line([(0, (y - y0) * z), (im.width, (y - y0) * z)], fill=(255, 255, 0), width=1) if not O.get("fin") else None; d.text((2, (y - y0) * z), str(y), fill=(255, 255, 0), font=f)
im.save(S, quality=92); print(S, im.size)
