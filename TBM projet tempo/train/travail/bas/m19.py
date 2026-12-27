import sys; sys.argv = ["x"]
sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/travail/bas/")
import numpy as np, t31 as T
from PIL import Image, ImageDraw, ImageOps
D = T.B + "vues/"
def cadre(v):
    q = T.VU[v]; f = q["fichier"]
    if v == "ndnrym": im = Image.open(T.B + "../../photos/ndnrym.jpg").convert("RGB").crop((20, 130, 820, 770)).resize((1172, 938), Image.LANCZOS)
    else: im = Image.open(T.B + "../../" + f).convert("RGB"); im = im.resize((1172, round(im.height * 1172 / im.width)), Image.LANCZOS)
    return im, Image.open(D + "r_%s.png" % v).convert("RGB")
for v, box, E, n in (("ndnrym", (480, 760, 700, 938), 4.4, "n14.png"), ("ndnrym", (600, 240, 800, 420), 4.6, "n15.png"), ("ndnrym", (20, 300, 240, 500), 4.4, "n16.png")):
    a, b = cadre(v); print(v, a.size, b.size); W = []
    for im in (a, b):
        c = im.crop(box).resize((int((box[2] - box[0]) * E), int((box[3] - box[1]) * E)), Image.LANCZOS); c = ImageOps.autocontrast(c, cutoff=(4, 1)); d = ImageDraw.Draw(c)
        for u in range(box[0] - box[0] % 20 + 20, box[2], 20): x = (u - box[0]) * E; d.line([(x, 0), (x, c.height)], fill=(230, 60, 60)); d.text((x + 2, 2), str(u), fill=(200, 0, 0))
        for w in range(box[1] - box[1] % 20 + 20, box[3], 20): y = (w - box[1]) * E; d.line([(0, y), (c.width, y)], fill=(60, 60, 230)); d.text((2, y + 1), str(w), fill=(0, 0, 200))
        W.append(c)
    if False: P = Image.new("RGB", (W[0].width, W[0].height * 2 + 8), "white"); P.paste(W[0], (0, 0)); P.paste(W[1], (0, W[0].height + 8))
    else: P = Image.new("RGB", (W[0].width * 2 + 8, W[0].height), "white"); P.paste(W[0], (0, 0)); P.paste(W[1], (W[0].width + 8, 0))
    P.save(D + n); print(P.size)
