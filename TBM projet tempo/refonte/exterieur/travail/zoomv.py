"""zoomv.py : agrandit des cadres de mes rendus : fichier x0 y0 x1 y1 sortie [facteur]"""
import sys
from PIL import Image
f, x0, y0, x1, y1, s = sys.argv[1], *map(int, sys.argv[2:6]), sys.argv[6]; k = float(sys.argv[7]) if len(sys.argv) > 7 else 3
im = Image.open(f).convert("RGB").crop((x0, y0, x1, y1)); im.resize((int(im.size[0] * k), int(im.size[1] * k)), Image.LANCZOS).save(s); print(s, im.size)
