# deroule.py sortie.jpg vue:COMPAS:cote[:gamma] ... : flanc du compas deroule (s en abscisse, w en ordonnee, +w en bas), photo puis rendu ; cote g = gauche avion (X > 0), d = droite
import sys, importlib.util, numpy as np
from PIL import Image, ImageDraw
sys.argv, A = [sys.argv[0]], sys.argv[1:]
B = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/travail/bas/"; sys.path.insert(0, B)
import t31 as T
from PIL import ImageFont
F = ImageFont.load_default(18); R = 150; S0, S1, W0, W1 = -.6, 5.7, -.95, .95
def chemin(haut, cote):
    col, ga = (-.01, -.88) if haut else (-.035, -.93); D = 3.49; k = (ga + 1.885) / 2.95; g = lambda s: ga + k * (s - 4.42); plus = (cote == "g") != haut
    if plus: s = np.array([-1, 0, 1.15, 1.35, 1.55, 1.75, 1.95, 2.2, D - col - .15, D - col + .15, 6]); x = np.array([1.9, 1.905, 1.925, 1.90, 1.83, 1.70, 1.54, D - 2.2, .13 + col, col, col])
    else: s = np.array([-1, 0, 1.25, 1.47, 1.7, 6]); x = np.array([-1.9, -1.89, -1.885, -1.86, g(1.7), g(6)])
    return s, (-x if haut else x)
def bil(im, u, v):
    h, w = im.shape[:2]; u = np.clip(u, 0, w - 1.01); v = np.clip(v, 0, h - 1.01); i, j = u.astype(int), v.astype(int); a, b = (u - i)[..., None], (v - j)[..., None]
    return im[j, i] * (1 - a) * (1 - b) + im[j, i + 1] * a * (1 - b) + im[j + 1, i] * (1 - a) * b + im[j + 1, i + 1] * a * b
L = []
for q in A[1:]:
    p = q.split(":"); v, g, c = p[:3]; gam = float(p[3]) if len(p) > 3 else 1.0; V = T.Vue(v); s, x = chemin(g.endswith("HAUT"), c); n, m = int((S1 - S0) * R), int((W1 - W0) * R)
    ss = np.linspace(S0, S1, n); ww = np.linspace(W0, W1, m); G = np.stack(np.meshgrid(ss, ww), -1).reshape(-1, 2); P = np.column_stack([np.interp(G[:, 0], s, x), G[:, 0], G[:, 1]]); uv = V.proj(g, P, T.LOC[g])
    ph = Image.open("C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/" + V.q["fichier"]).convert("RGB"); re_ = Image.open(B + "vues/r_%s.png" % v).convert("RGB")
    for nom, im in (("photo", ph), ("rendu", re_)):
        k = im.width / 1172; a = bil(np.asarray(im, float), uv[:, 0] * k, uv[:, 1] * k).reshape(m, n, 3)
        if nom == "photo": a = 255 * (a / 255) ** gam
        o = Image.fromarray(a.clip(0, 255).astype(np.uint8)); d = ImageDraw.Draw(o)
        for t in np.arange(-.8, .81, .1):
            y = (t - W0) * R; z = abs(round(t * 10)) % 5 == 0; d.line([(0, y), (14 if z else 7, y)], fill=(255, 0, 0)); d.line([(n - (14 if z else 7), y), (n, y)], fill=(255, 0, 0))
            if z: d.text((16, y - 10), "%+.1f" % t, fill=(255, 0, 0), font=F)
        for t in np.arange(0, 5.6, .5):
            xx = (t - S0) * R; d.line([(xx, 0), (xx, 8)], fill=(255, 0, 0)); d.text((xx + 2, 8), "%g" % t, fill=(255, 0, 0), font=F)
        d.text((60, m - 24), "%s %s %s %s" % (nom, v, g, c), fill=(0, 0, 255), font=F); L.append(o)
o = Image.new("RGB", (L[0].width, sum(i.height for i in L) + 6 * (len(L) - 1)), "white"); y = 0
for i in L: o.paste(i, (0, y)); y += i.height + 6
o.save(B + "vues/" + A[0], quality=92); print(o.size)
