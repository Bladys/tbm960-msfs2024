# face_dep.py sortie.jpg vue:COMPAS:w[:gamma] ... : face d'un compas depliee dans le plan w (x en abscisse, s vers le haut), photo puis rendu, contours de forge dessines
import sys, numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.argv, A = [sys.argv[0]], sys.argv[1:]
B = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/travail/bas/"; sys.path.insert(0, B)
import t31 as T
from deroule_outils import bil
F = ImageFont.load_default(18); R = 150; X0, X1, S0, S1 = -2.2, 2.2, -.7, 5.6; L = []
for q in A[1:]:
    p = q.split(":"); v, g = p[:2]; w = float(p[2]); gam = float(p[3]) if len(p) > 3 else 1.0; V = T.Vue(v); n, m = int((X1 - X0) * R), int((S1 - S0) * R)
    xx = np.linspace(X0, X1, n); ss = np.linspace(S1, S0, m); G = np.stack(np.meshgrid(xx, ss), -1).reshape(-1, 2); uv = V.proj(g, np.column_stack([G, np.full(len(G), w)]), T.LOC[g])
    ph = Image.open("C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/" + V.q["fichier"]).convert("RGB"); re_ = Image.open(B + "vues/r_%s.png" % v).convert("RGB")
    for nom, im in (("photo", ph), ("rendu", re_)):
        k = im.width / 1172; a = bil(np.asarray(im, float), uv[:, 0] * k, uv[:, 1] * k).reshape(m, n, 3)
        if nom == "photo": a = 255 * (a / 255) ** gam
        o = Image.fromarray(a.clip(0, 255).astype(np.uint8)); d = ImageDraw.Draw(o)
        for t in np.arange(-2, 2.01, .5): x = (t - X0) * R; d.line([(x, 0), (x, 10)], fill=(255, 0, 0)); d.text((x + 2, 8), "%g" % t, fill=(255, 0, 0), font=F)
        for t in np.arange(-.5, 5.6, .5): y = (S1 - t) * R; d.line([(0, y), (12, y)], fill=(255, 0, 0)); d.line([(n - 12, y), (n, y)], fill=(255, 0, 0)); d.text((14, y - 10), "%g" % t, fill=(255, 0, 0), font=F)
        d.text((60, m - 26), "%s %s %s w=%.2f" % (nom, v, g, w), fill=(0, 0, 255), font=F); L.append(o)
o = Image.new("RGB", (sum(i.width for i in L) + 6 * (len(L) - 1), L[0].height), "white"); x = 0
for i in L: o.paste(i, (x, 0)); x += i.width + 6
o.save(B + "vues/" + A[0], quality=92); print(o.size)
