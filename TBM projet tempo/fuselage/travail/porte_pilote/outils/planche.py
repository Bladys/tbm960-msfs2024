"""planche.py sortie.jpg largeur_colonne ncol image..."""
import sys
from PIL import Image
s, l, n = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); I = [Image.open(f).convert("RGB") for f in sys.argv[4:]]; I = [i.resize((l, int(i.height * l / i.width))) for i in I]
R = [I[k:k + n] for k in range(0, len(I), n)]; H = [max(i.height for i in r) for r in R]; im = Image.new("RGB", (n * (l + 6), sum(H) + 6 * len(H))); y = 0
for r, h in zip(R, H):
    for k, i in enumerate(r): im.paste(i, (k * (l + 6), y))
    y += h + 6
im.save(s, quality=88); print(s, im.size)
