"""retrouve l'echelle et la position du recadrage n330kt_ml_pil dans l'image entiere n330kt_ml (centre optique)"""
import numpy as np
from PIL import Image
from scipy.signal import fftconvolve
from scipy.optimize import minimize
R = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/recherche/portes/"
E = np.asarray(Image.open(R + "n330kt_ml.jpg").convert("L"), float); c = Image.open(R + "n330kt_ml_pil.jpg").convert("L")
def ncc(I, t):
    t = t - t.mean(); n = t.size; k = np.ones_like(t); s = fftconvolve(I, k, "valid"); s2 = fftconvolve(I * I, k, "valid"); v = np.maximum(s2 - s * s / n, 1e-6); return fftconvolve(I, t[::-1, ::-1], "valid") / np.sqrt(v * (t * t).sum())
best = (0,)
for z in np.arange(2.0, 4.6, .1):
    w, h = int(round(960 / z)), int(round(1560 / z)); t = np.asarray(c.resize((w, h), Image.LANCZOS), float)
    if h >= E.shape[0] or w >= E.shape[1]: continue
    m = ncc(E, t); j = np.unravel_index(m.argmax(), m.shape); best = max(best, (m.max(), z, j[1], j[0]))
print(best); z0 = best[1]
for z in np.arange(z0 - .1, z0 + .1, .01):
    w, h = int(round(960 / z)), int(round(1560 / z)); t = np.asarray(c.resize((w, h), Image.LANCZOS), float); m = ncc(E, t); j = np.unravel_index(m.argmax(), m.shape); best = max(best, (m.max(), z, j[1], j[0]))
print(best); q, z, x, y = best; print("taille entiere en px du recadrage", 1900 * z, 1214 * z, "centre optique", (950 - x) * z, (607 - y) * z)
