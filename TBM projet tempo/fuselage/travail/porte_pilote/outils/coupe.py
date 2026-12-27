# -*- coding: utf-8 -*-
"""coupe.py <image> x0,y0,x1,y1 echelle sortie [pas de graduation] : recadrage agrandi avec graduations en pixels de l'image d'origine"""
import sys
from PIL import Image, ImageDraw
W = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/"
f = sys.argv[1]; f = f if ":" in f else W + f; x0, y0, x1, y1 = [int(float(v)) for v in sys.argv[2].split(",")]; k = float(sys.argv[3]); pas = int(sys.argv[5]) if len(sys.argv) > 5 else 50
im = Image.open(f).convert("RGB").crop((x0, y0, x1, y1)); im = im.resize((int(im.width * k), int(im.height * k)), Image.LANCZOS); D = ImageDraw.Draw(im)
for x in range((x0 // pas + 1) * pas, x1, pas): D.line([((x - x0) * k, 0), ((x - x0) * k, 10)], fill=(255, 0, 0), width=2); D.text(((x - x0) * k + 3, 2), str(x), fill=(255, 0, 0))
for y in range((y0 // pas + 1) * pas, y1, pas): D.line([(0, (y - y0) * k), (10, (y - y0) * k)], fill=(255, 0, 0), width=2); D.text((3, (y - y0) * k + 3), str(y), fill=(255, 0, 0))
im.save(W + "travail/porte_pilote/vues/" + sys.argv[4]); print(im.size)
