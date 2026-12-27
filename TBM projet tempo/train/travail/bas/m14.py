import sys; sys.argv = ["x"]
sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/travail/bas/")
import numpy as np, t31 as T
from PIL import Image, ImageDraw, ImageOps, ImageFilter
D = T.B + "vues/"; k0 = 1172 / 800
src = Image.open(T.B + "../../photos/ndnrym.jpg").convert("RGB"); print(src.size)
u0, v0, u1, v1 = 40, 285, 640, 560; E = 3.0            # cadre 1172
def crop(im, plein):
    if plein: im = im.crop((int(20 + u0 / k0), int(130 + v0 / k0), int(20 + u1 / k0), int(130 + v1 / k0)))
    else: im = im.crop((u0, v0, u1, v1))
    return im.resize((int((u1 - u0) * E), int((v1 - v0) * E)), Image.LANCZOS)
a = crop(src, True); g = ImageOps.autocontrast(a.convert("L"), cutoff=(35, 1)); b = crop(Image.open(D + "r_ndnrym.png").convert("RGB"), False); g2 = ImageOps.autocontrast(b.convert("L"), cutoff=(35, .2))
W = Image.new("L", (g.width, g.height * 2 + 8), 255); W.paste(g, (0, 0)); W.paste(g2, (0, g.height + 8)); W.save(D + "n9.png"); print(W.size)
