"""calque.py rendu sortie x0 y0 x1 y1 k [seuil] : contours du rendu (rouge) poses sur la photo p17, meme cadre"""
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
r = Image.open(sys.argv[1]).convert("RGB"); p = Image.open("../../recherche/photos/vues/guide_p17.png").convert("RGB")
b = [float(v) for v in sys.argv[3:7]]; k = float(sys.argv[7]); s_ = float(sys.argv[8]) if len(sys.argv) > 8 else 26
if r.size != p.size: r = r.resize(p.size, Image.LANCZOS)
w, h = int((b[2] - b[0]) * k), int((b[3] - b[1]) * k)
P = p.resize((w, h), Image.BICUBIC, box=tuple(b)); R = r.resize((w, h), Image.BICUBIC, box=tuple(b)).filter(ImageFilter.GaussianBlur(k * .35)); a = np.asarray(R, float)
gx = np.zeros(a.shape[:2]); gy = gx.copy(); d = max(1, int(k * .5)); gx[:, d:-d] = np.abs(a[:, 2 * d:] - a[:, :-2 * d]).max(2); gy[d:-d] = np.abs(a[2 * d:] - a[:-2 * d]).max(2); g = np.hypot(gx, gy)
# maximum local le long du gradient (approche : horizontal ou vertical)
m = np.zeros(g.shape, bool); m[:, 1:-1] |= (gx[:, 1:-1] >= gy[:, 1:-1]) & (g[:, 1:-1] >= g[:, 2:]) & (g[:, 1:-1] > g[:, :-2]); m[1:-1] |= (gy[1:-1] > gx[1:-1]) & (g[1:-1] >= g[2:]) & (g[1:-1] > g[:-2]); m &= g > s_
o = np.asarray(P).copy(); e = m.copy(); e[:, 1:] |= m[:, :-1]; e[1:] |= m[:-1]; o[e] = [255, 0, 0]; I = Image.fromarray(o); D = ImageDraw.Draw(I)
for x in range(int(b[0] // 20 + 1) * 20, int(b[2]), 20): D.line([((x - b[0]) * k, 0), ((x - b[0]) * k, 8)], fill=(0, 0, 255)); D.text(((x - b[0]) * k + 2, 0), str(x), fill=(0, 0, 255))
for y in range(int(b[1] // 20 + 1) * 20, int(b[3]), 20): D.line([(0, (y - b[1]) * k), (8, (y - b[1]) * k)], fill=(0, 0, 255)); D.text((10, (y - b[1]) * k - 5), str(y), fill=(0, 0, 255))
I.save(sys.argv[2], quality=92); print(I.size)
