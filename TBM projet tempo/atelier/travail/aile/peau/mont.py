import sys
from PIL import Image
# montage de recadrages : fichiers en arguments, sortie en premier
o, L = sys.argv[1], [Image.open(f).convert("RGB") for f in sys.argv[2:]]
h = 700; L = [i.resize((max(1, int(i.width * h / i.height)), h)) for i in L]; W = sum(i.width for i in L); M = Image.new("RGB", (W, h)); x = 0
for i in L: M.paste(i, (x, 0)); x += i.width
M.thumbnail((2000, 2000)); M.save(o, quality=90)
