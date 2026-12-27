import sys; sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/travail/bas"); from rayon import *
from PIL import Image, ImageOps
T = W
def photo(v): return Image.open(T + V[v]["fichier"]).convert("RGB")
def crop(v, x0, y0, x1, y1, L, g=1.0):
    p = photo(v); a = p.crop((int(x0 * p.width), int(y0 * p.height), int(x1 * p.width), int(y1 * p.height))); k = L / a.width; a = a.resize((L, int(a.height * k)), Image.BICUBIC); print(v, p.size, a.size)
    return a.point([min(255, int(255 * (i / 255) ** g)) for i in range(256)] * 3) if g != 1 else a
a = crop("a08_f", .26, .12, .50, .42, 1000, 1.9); b = crop("6prd11_f", .52, .38, .80, .70, 1000, 1.9)
o = Image.new("RGB", (a.width + b.width + 10, max(a.height, b.height)), "white"); o.paste(a, (0, 0)); o.paste(b, (a.width + 10, 0)); o.save(B + "z30.jpg", quality=92)
for w in (-.45, -.3, 0, .2): print("boule haut w", w, np.round(coupe("6prd11_f", .696, .526, "COMPAS_HAUT", MH, 2, w), 3))
