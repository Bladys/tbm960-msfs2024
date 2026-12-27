# planche.py sortie.png colonnes image... : captures reunies, reduites
import sys, pathlib
from PIL import Image, ImageDraw
s, c, L = sys.argv[1], int(sys.argv[2]), [pathlib.Path(x) for x in sys.argv[3:]]
l, h = (1464, 984) if c == 1 else (760, 511)
n = (len(L) + c - 1) // c; P = Image.new("RGB", (c * l + (c - 1) * 8, n * (h + 22)), "#303030"); d = ImageDraw.Draw(P)
for i, f in enumerate(L):
    x, y = (i % c) * (l + 8), (i // c) * (h + 22); d.text((x + 6, y + 5), f.stem, fill="#ffff00"); P.paste(Image.open(f).convert("RGB").resize((l, h), Image.LANCZOS), (x, y + 22))
P.save(s); print(s, P.size)
