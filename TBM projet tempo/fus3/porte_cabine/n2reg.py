import numpy as np, sys
from PIL import Image
from scipy.signal import fftconvolve
W = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/"; V = W + "fuselage/recherche/photos/vues/"
a = np.asarray(Image.open(V + "seuil_n2pd.png").convert("L"), float); b = Image.open(V + "n2pd_seuil.png").convert("L"); best = []
def ncc(A, t):
    t = t - t.mean(); n = np.sqrt((t ** 2).sum()); c = fftconvolve(A, t[::-1, ::-1], mode="valid"); m = fftconvolve(A, np.ones_like(t), mode="valid") / t.size; e = fftconvolve(A ** 2, np.ones_like(t), mode="valid") - t.size * m ** 2; r = c / (n * np.sqrt(np.maximum(e, 1))); i, j = np.unravel_index(r.argmax(), r.shape); return r[i, j], j, i
for s in np.arange(2.62, 2.86, .02):
    t = np.asarray(b.resize((int(b.width / s), int(b.height / s)), Image.LANCZOS), float); R = []
    for x0, y0, w, h in ((560, 40, 200, 170), (380, 230, 320, 130), (1000, 180, 220, 140), (1480, 230, 230, 130), (240, 40, 200, 160), (820, 160, 200, 200), (1700, 160, 180, 200)):
        q = t[int(y0 / s):int((y0 + h) / s), int(x0 / s):int((x0 + w) / s)]; r, j, i = ncc(a[1150:1500, 150:1050], q); R.append((r, j + 150 - int(x0 / s), i + 1150 - int(y0 / s)))
    R = np.array(R); print("%.2f" % s, "moy %.3f" % R[:, 0].mean(), R[:, 0].round(2), R[:, 1:].astype(int).tolist())
