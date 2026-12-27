# -*- coding: utf-8 -*-
"""Bas de jupe de lksn93 (flanc droit du 960) : photo agrandie, contraste etire, et rendu du modele au meme cadrage."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageFilter
from trace import Vue, TR
D = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + "/"
def planche(n, c, demi, sortie, k=9):
    V = Vue(n, 1.0); a, b = V.px(np.array([c, (c[0], c[1] + 1, c[2])])); u = np.hypot(*(a - b)); r = demi * u; q = [int(a[0] - r), int(a[1] - r), int(a[0] + r), int(a[1] + r)]
    im = V.im.crop(q); R = Image.open(D + "vues/r_%s.png" % n).convert("RGB"); f = R.width / V.im.width; ren = R.crop([int(x * f) for x in q])
    t = 1000; im = im.resize((t, t), Image.LANCZOS); ren = ren.resize((t, t), Image.LANCZOS); A = np.asarray(im).astype(float); G = A.mean(2)
    fl = np.asarray(Image.fromarray(np.clip(G, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(60))).astype(float); g = np.asarray(Image.fromarray(np.clip(G, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(k))).astype(float); L = np.clip(128 + (g - fl) * 5, 0, 255)
    GR = np.asarray(ren).astype(float).mean(2); f2 = np.asarray(Image.fromarray(GR.astype(np.uint8)).filter(ImageFilter.GaussianBlur(60))).astype(float); g2 = np.asarray(Image.fromarray(GR.astype(np.uint8)).filter(ImageFilter.GaussianBlur(k))).astype(float); L2 = np.clip(128 + (g2 - f2) * 5, 0, 255)
    lo, hi = np.percentile(A, 2), np.percentile(A, 98); A = np.clip((A - lo) / (hi - lo), 0, 1) * 255
    def rgb(x): return np.repeat(x[:, :, None], 3, 2)
    W = np.concatenate([np.concatenate([A, rgb(L)], 1), np.concatenate([np.asarray(ren).astype(float), rgb(L2)], 1)], 0); Image.fromarray(W.astype(np.uint8)).save(D + "ref/" + sortie, quality=91); print(n, "%.1f px/in" % u, sortie)
if __name__ == "__main__":
    planche("lksn93", (-2.2, 15.7, 0), 2.4, "w43.jpg"); planche("ydy4d3", (2.4, 15.7, 0), 1.9, "w61.jpg", 6)
