import sys; sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/nez3/train_haut"); sys.dont_write_bytecode = True
from projz import *
from PIL import Image, ImageDraw
im = Image.open(W + "/train/photos/z1ljcq.jpg").convert("RGB"); k = 4; x0, y0, x1, y1 = 620, 200, 860, 380
a = np.asarray(im.crop((x0, y0, x1, y1)).resize(((x1 - x0) * k, (y1 - y0) * k), Image.LANCZOS)).astype(float) / 255; ims = []
F = np.array([-2.96, -23.2, -73.0]); T = np.array([-4.40, -24.0, -92.0]); d = (T - F) / np.linalg.norm(T - F); e1 = np.cross(d, [0, 1, 0]); e1 /= np.linalg.norm(e1); e2 = np.cross(d, e1); t = np.linspace(0, 2 * np.pi, 49)
def cer(aa, r): c = F + d * (aa - F[2]) / d[2]; return [tuple((q[:2] - (x0, y0)) * k) for q in pz(c + r * (np.cos(t)[:, None] * e1 + np.sin(t)[:, None] * e2))]
for col, dec in ((-76.3, 0), (-77.2, 0), (-78.0, 0)):
    o = Image.fromarray((255 * np.clip(a * 1.5, 0, 1) ** .6).astype("uint8")); g = ImageDraw.Draw(o)
    for aa, r, c in ((col + .55, .86, (0, 255, 0)), (col - .55, .86, (0, 200, 255)), (col - .6, .58, (255, 255, 0)), (-84, .58, (255, 255, 0)), (-73.0, .2, (255, 0, 0))): g.line(cer(aa, r), fill=c, width=2)
    g.text((10, 10), "collier %.1f" % col, fill=(255, 255, 255)); ims.append(o)
o = Image.new("RGB", (sum(i.width for i in ims) // 1, ims[0].height)); x = 0
for i in ims: o.paste(i, (x, 0)); x += i.width
o = o.resize((o.width * 2 // 3, o.height * 2 // 3)); o.save("vues/p_col.png"); print(o.size)
