from planche import *
from PIL import ImageDraw
a = Image.open(W + "p_hub_nous.png").convert("RGB"); b = Image.open(W + "p_hub_vrai.png").convert("RGB"); print(a.size, b.size)
w, h = a.size; o = Image.new("RGB", (w, h * 2 + 6), "white"); o.paste(a, (0, 0)); o.paste(b, (0, h + 6))
d = ImageDraw.Draw(o)
for x in range(0, w, 50): d.line([(x, 0), (x, 2 * h + 6)], fill=(255, 255, 0) if x % 100 == 0 else (120, 120, 0), width=1)
o.save(W + "hub_grille.png"); print(o.size)
