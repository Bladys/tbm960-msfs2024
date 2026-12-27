# -*- coding: utf-8 -*-
"""md_photo.py : vignettes des vis et de la cellule du MD302 sur les photos A, D, E, N, avec une grille en pixels de la photo, pour trianguler leur place et leur hauteur."""
from redresse import *
from PIL import ImageDraw
import essai, bandeau as BA
Z = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/planche_centre/travail/ref/"
u0, v0 = BA.MD[0], BA.MD[1]; P = dict(hg=(-66.3, 26.55), hd=(66.3, 26.55), bg=(-66.3, -26.55), bd=(66.3, -26.55), cel=(0, 22.6)); c = 300
o = Image.new("RGB", (5 * (c + 6), 4 * (c + 6)), (90, 0, 0)); I_ = {}
for j, k in enumerate("ADEN"):
    a = photo(k)
    for i, (n, (x, y)) in enumerate(P.items()):
        q = proj(CAM[k], H2P(pt("bandeau", -(u0 + x) / 25.4, v0 + y, 0.0)))[0]; d = {"A": 24, "D": 24, "E": 24, "N": 30}[k]; x0, y0 = np.round(q).astype(int) - d // 2
        if x0 < 0 or y0 < 0 or x0 + d > a.shape[1] or y0 + d > a.shape[0]: print(k, n, "hors", q); continue
        m = a[y0:y0 + d, x0:x0 + d]; lo, hi = np.percentile(m, 1), np.percentile(m, 99.5); im = Image.fromarray((255 * np.clip((m - lo) / max(hi - lo, 1), 0, 1) ** .8).astype(np.uint8)).resize((c, c), Image.BICUBIC); g = ImageDraw.Draw(im); s = c / d
        for t in range(0, d, 5): g.line([(t * s, 0), (t * s, 6)], fill=(255, 255, 0)); g.text((t * s + 2, 6), str(x0 + t), fill=(255, 255, 0)); g.line([(0, t * s), (6, t * s)], fill=(0, 255, 255)); g.text((8, t * s - 5), str(y0 + t), fill=(0, 255, 255))
        e = (q - (x0, y0)) * s; g.ellipse([e[0] - 3, e[1] - 3, e[0] + 3, e[1] + 3], outline=(0, 255, 0)); g.text((c - 60, c - 14), "%s %s" % (k, n), fill=(255, 120, 120)); o.paste(im, (i * (c + 6), j * (c + 6)))
o.save(Z + "md_photo.png"); print(o.size)
