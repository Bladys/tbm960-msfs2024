import io, contextlib, sys
with contextlib.redirect_stdout(io.StringIO()): from mesure import *
from PIL import Image
T = r"C:\Users\Rays\.claude\projects\H--TBM-980-TBM-960\ad593b84-57c0-4319-bc90-a8f67d28efc5\tool-results\mcp-Claude_Browser-blob-1797954991115-f0spix.jpg"
I = np.asarray(Image.open(T).convert("L"), float); print(I.shape)
kc = 2 * 1166 / 1574                                            # pixels du recadrage par pixel 4K
def vers_zz(P): return [(((2420 + x / kc) - 1200) * V.E2 * 1.645, ((1380 + y / kc) * V.E2) * 1.645) for x, y in P]
def plan(P, x0=23.1):
    O = []
    for u in ecran("877", vers_zz(P)):
        c, d = rayon("877", u); t = np.linspace(1, 260, 8000); X = c + t[:, None] * d; i = np.where((X[:-1, 0] - x0) * (X[1:, 0] - x0) <= 0)[0][0]; O.append([X[i, 1], SM(-3.85 - X[i, 2])])
    return np.array(O)
def periode(L):
    L = L - np.convolve(np.pad(L, 40, "edge"), np.ones(81) / 81, "valid"); n = 16 * len(L); F = np.abs(np.fft.rfft(L * np.hanning(len(L)), n)); k = np.arange(len(F)) / n; m = (k > 1 / 45) & (k < 1 / 6); return 1 / k[m][np.argmax(F[m])]
for x in (120, 300, 450, 600, 750, 900, 1050):
    for y0, y1 in ((430, 640), (640, 900)):
        p = np.mean([periode(I[y0:y1, x + j]) for j in range(-8, 9)]); a, b = plan([(x, (y0 + y1) / 2 - 50), (x, (y0 + y1) / 2 + 50)]); print("x %4d y %d-%d : rangees tous les %.2f px = %.3f in" % (x, y0, y1, p, p * np.linalg.norm(a - b) / 100))
# pas le long d'une rangee : on suit la direction des rangees
for x0, x1, y in ((350, 560, 330), (300, 520, 640), (700, 1000, 640)):
    A = plan([(x0, y), (x1, y)]); best = None
    for pente in np.linspace(.0, .22, 45):
        xs = np.arange(x0, x1); ys = y + pente * (xs - x0); L = np.array([I[int(round(v)), u] for u, v in zip(xs, ys)]); L = L - L.mean(); F = np.abs(np.fft.rfft(L * np.hanning(len(L)), 8 * len(L))); k = np.arange(len(F)) / (8 * len(L)); m = (k > 1 / 40) & (k < 1 / 7); v = F[m].max(); q = 1 / k[m][np.argmax(F[m])]
        if best is None or v > best[0]: best = (v, pente, q)
    s = np.array(plan([(x0, y), (x1, y + best[1] * (x1 - x0))])); print("rangee pres de (%d, %d) : pente %.3f, pas %.2f px = %.3f in" % (x0, y, best[1], best[2], best[2] * np.linalg.norm(s[1] - s[0]) / (x1 - x0)))
