# retrouve la place des agrandissements dans la photo calee (correlation normalisee)
import sys, numpy as np
from PIL import Image
D = "H:/TBM 980/TBM 960/TBM projet tempo/fuselage/recherche/portes/"
g = np.asarray(Image.open(D + "hahf_portes.jpg").convert("L"), float); H, W = g.shape
def ncc(t):
    h, w = t.shape; t = t - t.mean(); F = np.fft.rfft2(g, (H + h, W + w)); T = np.fft.rfft2(t[::-1, ::-1], (H + h, W + w)); c = np.fft.irfft2(F * T, (H + h, W + w))[h - 1:H, w - 1:W]
    I = np.pad(np.cumsum(np.cumsum(g, 0), 1), ((1, 0), (1, 0))); J = np.pad(np.cumsum(np.cumsum(g * g, 0), 1), ((1, 0), (1, 0))); s = lambda K: K[h:, w:] - K[:-h, w:] - K[h:, :-w] + K[:-h, :-w]; n = h * w; v = s(J) - s(I) ** 2 / n
    return c / np.sqrt(np.maximum(v, 1) * (t * t).sum())
for f in sys.argv[1:]:
    im = Image.open(D + f).convert("L"); best = None
    for tour in range(3):
        S = np.geomspace(1.05, 6, 40) if tour == 0 else best[1] * np.linspace(1 - .05 / 6 ** (tour - 1), 1 + .05 / 6 ** (tour - 1), 21)
        for s in S:
            w, h = round(im.width / s), round(im.height / s)
            if w >= W or h >= H or w < 60: continue
            c = ncc(np.asarray(im.resize((w, h), Image.LANCZOS), float)); k = np.unravel_index(c.argmax(), c.shape)
            if best is None or c[k] > best[0]: best = (float(c[k]), float(s), int(k[1]), int(k[0]), w, h)
    print(f, "corr %.3f echelle %.4f cadre %d,%d,%d,%d" % (best[0], best[1], best[2], best[3], best[2] + best[4], best[3] + best[5]), flush=True)
