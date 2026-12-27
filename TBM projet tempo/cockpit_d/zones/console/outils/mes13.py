import sys; sys.path.insert(0, ".")
import numpy as np, photos as PH, math
from PIL import Image, ImageDraw
from cotes import *
Image.MAX_IMAGE_PIXELS = None; C = PH.C
L = []
for im in "BD":
    I = np.asarray(Image.open(C + PH.FIC[im]).convert("RGB")).astype(float); xs = np.arange(-45, 45.01, .1); th = np.arange(-24, 50, .15); X, T = np.meshgrid(xs, th); t = np.radians(T.ravel()); Q = np.stack([PIV[0] - X.ravel() / MM, PIV[1] + RA * np.cos(t) / MM, PIV[2] - RA * np.sin(t) / MM], 1); p = PH.proj(im, Q); i, j = np.clip(p[:, 1].round().astype(int), 0, I.shape[0] - 1), np.clip(p[:, 0].round().astype(int), 0, I.shape[1] - 1); A = I[i, j].reshape(*X.shape, 3); A = 255 * (A / 255) ** (1 / 1.5); Z = Image.fromarray(A.astype(np.uint8)).resize((900, 1000), Image.LANCZOS); d = ImageDraw.Draw(Z)
    for x in range(-40, 41, 10): d.line(((x + 45) * 10, 0, (x + 45) * 10, 12 if x else 1000), fill="yellow"); d.text(((x + 45) * 10 + 2, 0), str(x), fill="yellow")
    for a in range(-20, 50, 10): v = (a + 24) / 74 * 1000; d.line((0, v, 12, v), fill="yellow"); d.text((14, v - 6), str(a), fill="yellow")
    L.append(Z)
W = Image.new("RGB", (1810, 1000)); W.paste(L[0], (0, 0)); W.paste(L[1], (910, 0)); W.save("../brouillon/dos_plat.jpg", quality=90)
