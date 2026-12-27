# -*- coding: utf-8 -*-
"""Photo de face du 960 avec la pose recalee : t98.py sortie.jpg "x,y,z:demi-largeur:bas:haut" ... -> photo (niveaux etales) | aretes du rendu dessus | rendu, a la meme echelle, gradue."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, json
from PIL import Image, ImageDraw, ImageFilter, ImageOps
import sept as S
S.CAMS = S.charge("sym"); TR = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train"; D = TR + "/travail/corps/"; VU = json.load(open(TR + "/vues.json")); FEN = dict(P1=(900, 1900, 2300, 1500), P2=(1400, 2950, 1150, 1250)); T_ = 900
def cadre(q):
    c, demi = q.split(":")[:2]; c = [float(v) for v in c.split(",")]; a, b = S.proj("P", [c, (c[0] + 1, c[1], c[2])]); r = float(demi) * np.hypot(*(b - a)); return a[0] - r, a[1] - r, 2 * r
def brut(q, X, Y): x0, y0, l = cadre(q); return x0 + X * l / T_, y0 + Y * l / T_
def morceau(src, box, x0, y0, l):
    """src : image couvrant box=(x,y,w,h) de la photo ; rend la fenetre demandee en T_ x T_"""
    k = src.width / box[2]; return src.transform((T_, T_), Image.AFFINE, (l / T_ * k, 0, (x0 - box[0]) * k, 0, l / T_ * k, (y0 - box[1]) * k), Image.BICUBIC)
def photo(q):
    x0, y0, l = cadre(q); best = None
    for n, v in VU.items():
        if v["photo"] != "aopa": continue
        im = Image.open(TR + "/" + v["fichier"]); h = v["w"] * im.height / im.width; cx, cy = x0 + l / 2, y0 + l / 2; ov = max(0, min(x0 + l, v["x0"] + v["w"]) - max(x0, v["x0"])) * max(0, min(y0 + l, v["y0"] + h) - max(y0, v["y0"])) / l / l; s = ov * (im.width / v["w"]) ** .3
        if best is None or s > best[0]: best = (s, n, im.convert("RGB"), (v["x0"], v["y0"], v["w"], h))
    return best[1], morceau(best[2], best[3], x0, y0, l)
def planche(q):
    g = q.split(":"); lo, hi = (float(g[2]), float(g[3])) if len(g) > 3 else (0, 255); x0, y0, l = cadre(q); n, a = photo(q); A = np.asarray(a).astype(float); a = Image.fromarray((np.clip((A - lo) / (hi - lo), 0, 1) * 255).astype(np.uint8))
    b = None
    for k, (fx, fy, fw, fh) in FEN.items():
        if fx <= x0 + l / 2 <= fx + fw and fy <= y0 + l / 2 <= fy + fh and (b is None or min(x0 - fx, y0 - fy, fx + fw - x0 - l, fy + fh - y0 - l) > b[0]): b = (min(x0 - fx, y0 - fy, fx + fw - x0 - l, fy + fh - y0 - l), k)
    r = morceau(Image.open(D + "vues/tr_%s.png" % b[1]).convert("RGB"), FEN[b[1]], x0, y0, l)
    G = np.asarray(ImageOps.autocontrast(r.convert("L")).filter(ImageFilter.GaussianBlur(1.6))).astype(float); e = np.hypot(np.gradient(G, axis=0), np.gradient(G, axis=1)); s = a.copy(); s.paste((0, 255, 60), mask=Image.fromarray(((e > 6) * 255).astype(np.uint8))); o = [a, s, r]
    for im in o:
        d = ImageDraw.Draw(im); d.text((14, 14), "%s %s %.0f px/in" % (n, q, T_ / 2 / float(g[1])), fill=(255, 0, 0))
        for t in range(100, T_, 100): d.line([(t, 0), (t, 8)], fill=(255, 0, 0)); d.line([(0, t), (8, t)], fill=(255, 0, 0)); d.text((t + 2, 0), str(t), fill=(255, 0, 0)); d.text((10, t - 6), str(t), fill=(255, 0, 0))
    return o
if __name__ == "__main__":
    L = [planche(q) for q in sys.argv[2:]]; w = Image.new("RGB", (3 * T_ + 12, len(L) * (T_ + 6)))
    for i, o in enumerate(L):
        for j, im in enumerate(o): w.paste(im, (j * (T_ + 6), i * (T_ + 6)))
    w.save(D + "ref/" + sys.argv[1], quality=92); print(w.size)
