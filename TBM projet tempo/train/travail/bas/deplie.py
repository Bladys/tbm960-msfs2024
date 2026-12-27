# deplie.py <vue> <COMPAS_BAS|COMPAS_HAUT> <gauche|droite> <sortie> [ds dw] : flanc d'un compas deplie en (s, w), photo en haut, rendu en bas ; ds, dw : recalage de la photo
import sys, os
A = sys.argv[1:]; sys.argv = ["x"]
B = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/travail/bas/"; sys.path.insert(0, B)
import numpy as np, t31 as T
from PIL import Image, ImageDraw, ImageOps
v, g, cote, out = A[:4]; dec = [float(a) for a in A[4:8]] if len(A) > 4 else [0, 0, 0, 0]
V = T.Vue(v); L = T.LOC[g]; LB, LH = 5.3992, 5.2906; K_ = 330; s0, s1, w0, w1 = -.2, 5.6, -.62, .72
def flanc(s):                                                                     # x du bord exterieur, repere de la piece
    haut = g == "COMPAS_HAUT"; diag = (cote == "gauche") != haut                  # inferieur : diagonale a gauche de l'avion (x > 0) ; superieur : a droite
    if diag: x = np.interp(s, [1.35, 1.55, 1.75], [1.90, 1.90, 1.74]); x = np.where(s > 1.75, 3.49 - s, x); x = np.maximum(x, -.01 if haut else -.035); return -x if haut else x
    ga, Lx = (-.88, LH) if haut else (-.93, LB); f = lambda q: ga + (ga + 1.885) / 2.95 * (q - 4.42); x = np.interp(s, [1.47, Lx - 1.5, Lx - .86, Lx - .70, 5.2], [-1.885, f(Lx - 1.5) - .012, f(Lx - .86) - .04, f(Lx - .70) - .022, f(Lx - .70) - .016]); return -x if haut else x
def plein():
    if v == "ndnrym": im = Image.open(B + "../../photos/ndnrym.jpg").convert("RGB"); q = T.VU[v]; return im, (lambda u, w: (u * q["w"] / 1172 + q["x0"], w * q["w"] / 1172 + q["y0"]))
    f = T.VU[v]["fichier"]; f = f if os.path.exists(f) else (B + f if os.path.exists(B + f) else B + "../../" + f); im = Image.open(f).convert("RGB"); k = im.width / 1172; return im, (lambda u, w: (u * k, w * k))
S, Wm = np.meshgrid(np.arange(s0, s1, 1 / K_), np.arange(w1, w0, -1 / K_)); X = flanc(S)
def releve(im, f, d=(0, 0, 0, 0)):
    a = np.asarray(im, float); P = np.stack([X, S, Wm], -1).reshape(-1, 3); q = V.proj(g, P, L); s = P[:, 1]; k = (s - 0) / 5.3; q = q + np.stack([d[0] + (d[2] - d[0]) * k, d[1] + (d[3] - d[1]) * k], 1)      # decalage lineaire du pivot (d0, d1) au genou (d2, d3)
    u, w = f(q[:, 0], q[:, 1]); u = np.clip(u, 0, a.shape[1] - 1.01); w = np.clip(w, 0, a.shape[0] - 1.01); i, j = u.astype(int), w.astype(int); fu, fw = (u - i)[:, None], (w - j)[:, None]
    r = (a[j, i] * (1 - fu) + a[j, i + 1] * fu) * (1 - fw) + (a[j + 1, i] * (1 - fu) + a[j + 1, i + 1] * fu) * fw; return Image.fromarray(r.reshape(S.shape + (3,)).clip(0, 255).astype("uint8"))
ims = [releve(*plein(), dec), releve(Image.open(B + "vues/r_%s.png" % v).convert("RGB"), lambda u, w: (u, w))]; ims = [ImageOps.autocontrast(ImageOps.grayscale(i), cutoff=(c, 1)).convert("RGB") for i, c in zip(ims, (30, 22))]
for im in ims:
    d = ImageDraw.Draw(im)
    for s in np.arange(np.ceil(s0 * 2) / 2, s1, .5): x = (s - s0) * K_; d.line([(x, 0), (x, im.height)], fill=(230, 60, 60)); d.text((x + 2, 2), "%.1f" % s, fill=(255, 0, 0))
    for w in np.arange(-.9, .91, .1): y = (w1 - w) * K_; d.line([(0, y), (im.width if abs(w) < 1e-6 else 12, y)], fill=(60, 60, 230)); d.text((14, y - 5), "%.1f" % w, fill=(0, 0, 255))
    for s in np.arange(.5, s1, .5):
        for w in np.arange(-.8, .81, .1): x, y = (s - s0) * K_, (w1 - w) * K_; d.line([(x - 3, y), (x + 3, y)], fill=(60, 60, 230))
P = Image.new("RGB", (ims[0].width, ims[0].height * 2 + 8), "white"); P.paste(ims[0], (0, 0)); P.paste(ims[1], (0, ims[0].height + 8)); P.save(B + "vues/" + out); print(out, P.size)
