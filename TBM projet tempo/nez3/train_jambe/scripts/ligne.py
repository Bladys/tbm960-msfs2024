# ligne.py v... : bande sombre entre la jupe et le collier sur la vue ydy4d3 (39,3 px par pouce) : largeur a mi-hauteur et contraste, face a la photo F-HAHF
import sys, numpy as np
from PIL import Image, ImageFilter
W = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/"; V = W + "nez3/train_jambe/"
def ech(im, x, y):
    x0, y0 = np.floor(x).astype(int), np.floor(y).astype(int); a, b = x - x0, y - y0; return im[y0, x0] * (1 - a) * (1 - b) + im[y0, x0 + 1] * a * (1 - b) + im[y0 + 1, x0] * (1 - a) * b + im[y0 + 1, x0 + 1] * a * b
def mes(nom, f, A, B, flou=0):
    im = Image.open(f).convert("RGB"); im = im.filter(ImageFilter.GaussianBlur(flou)) if flou else im; c = np.asarray(im).astype(float); L = c @ (.2126, .7152, .0722); A, B = np.array(A, float), np.array(B, float); u = (B - A) / np.linalg.norm(B - A); n = np.array((-u[1], u[0])); s = np.arange(-14, 14.01, .25); R = []
    for t in np.linspace(.42, .74, 28):                                          # chaque coupe est recalee sur son minimum
        p = A + (B - A) * t; q = ech(L, p[0] + s * n[0], p[1] + s * n[1]); i = np.argmin(np.where(abs(s) < 8, q, 1e9)); R.append((s[i], q[i], np.interp(np.arange(-8, 8.01, .25), s - s[i], q, left=np.nan, right=np.nan)))
    q = np.nanmean([r[2] for r in R], 0); d = np.arange(-8, 8.01, .25); fond = (np.nanmean(q[(d > -8) & (d < -5.5)]) + np.nanmean(q[(d > 5.5) & (d < 8)])) / 2; m = q.min(); k = np.where(q < (fond + m) / 2)[0]; print("%-12s fond %5.0f  creux %5.0f  largeur a mi-hauteur %.1f px = %.3f in ; surface %.3f in" % (nom, fond, m, (k[-1] - k[0]) * .25, (k[-1] - k[0]) * .25 / 39.3, np.clip(fond - q, 0, None)[(abs(d) < 5.5)].sum() * .25 / fond / 39.3))
mes("photo", W + "train/vues/ydy4d3.jpg", (539, 245), (661.6, 272))
for v in sys.argv[1:]:
    for f in (0, 2.0): mes(v + (" flou" if f else ""), V + "vues/%s/r_ydy4d3.png" % v, (546.6, 233.6), (685, 267.7), f)
