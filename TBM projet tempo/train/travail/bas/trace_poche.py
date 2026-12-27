# trace_poche.py sortie.jpg vue COMPAS w x0,x1,s0,s1 gamma [photo|rendu] : face depliee a grande echelle, avec quadrillage de reperes tous les 0,1 in sur les bords et croix tous les 0,5
import sys, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.argv, A = [sys.argv[0]], sys.argv[1:]
B = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/travail/bas/"; sys.path.insert(0, B)
import t31 as T
from deroule_outils import bil
F = ImageFont.load_default(20); v, g, w = A[1], A[2], float(A[3]); X0, X1, S0, S1 = [float(q) for q in A[4].split(",")]; gam = float(A[5]); src = A[6] if len(A) > 6 else "photo"
R = 1500 / (X1 - X0); V = T.Vue(v); n, m = 1500, int((S1 - S0) * R); xx = np.linspace(X0, X1, n); ss = np.linspace(S1, S0, m); G = np.stack(np.meshgrid(xx, ss), -1).reshape(-1, 2); uv = V.proj(g, np.column_stack([G, np.full(len(G), w)]), T.LOC[g])
im = Image.open("C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/" + V.q["fichier"]).convert("RGB") if src == "photo" else Image.open(B + "vues/r_%s.png" % v).convert("RGB"); k = im.width / 1172; a = bil(np.asarray(im, float), uv[:, 0] * k, uv[:, 1] * k).reshape(m, n, 3); a = 255 * (a / 255) ** (gam if src == "photo" else 1)
o = Image.fromarray(a.clip(0, 255).astype(np.uint8)); o = o.filter(ImageFilter.UnsharpMask(6, 90, 2)) if src == "photo" else o; d = ImageDraw.Draw(o)
for i in range(int(np.ceil(X0 * 10)), int(X1 * 10) + 1):
    x = (i / 10 - X0) * R; z = i % 5 == 0; d.line([(x, 0), (x, 16 if z else 7)], fill=(255, 0, 0), width=2); d.line([(x, m - (16 if z else 7)), (x, m)], fill=(255, 0, 0), width=2)
    if z: d.text((x + 3, 14), "%.1f" % (i / 10), fill=(255, 0, 0), font=F)
for j in range(int(np.ceil(S0 * 10)), int(S1 * 10) + 1):
    y = (S1 - j / 10) * R; z = j % 5 == 0; d.line([(0, y), (16 if z else 7, y)], fill=(255, 0, 0), width=2); d.line([(n - (16 if z else 7), y), (n, y)], fill=(255, 0, 0), width=2)
    if z: d.text((18, y - 11), "%.1f" % (j / 10), fill=(255, 0, 0), font=F)
for i in range(int(np.ceil(X0 * 2)), int(X1 * 2) + 1):
    for j in range(int(np.ceil(S0 * 2)), int(S1 * 2) + 1):
        x, y = (i / 2 - X0) * R, (S1 - j / 2) * R; d.line([(x - 5, y), (x + 5, y)], fill=(0, 120, 255)); d.line([(x, y - 5), (x, y + 5)], fill=(0, 120, 255))
d.text((60, m - 40), "%s %s %s w=%.2f" % (src, v, g, w), fill=(0, 0, 255), font=F); o.save(B + "vues/" + A[0], quality=93); print(o.size)
