"""met côte à côte une photo de référence et le rendu du même angle : montage.py <sortie> <hauteur> <image> [<image> ...]"""
import sys
from PIL import Image
o, h = sys.argv[1], int(sys.argv[2]); L = [Image.open(f).convert("RGB") for f in sys.argv[3:]]; L = [i.resize((int(i.width * h / i.height), h), Image.LANCZOS) for i in L]
s = Image.new("RGB", (sum(i.width for i in L) + 10 * (len(L) - 1), h), (255, 0, 255)); x = 0
for i in L: s.paste(i, (x, 0)); x += i.width + 10
s.save(o); print(o, s.size)
