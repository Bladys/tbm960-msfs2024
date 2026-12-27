# rapports de clarte lineaire entre zones de la photo officielle b et de notre image a la meme camera ; zones en pixels de la photo (1500 x 1001) relevees a l'oeil
import sys, numpy as np
from PIL import Image
P, Q = sys.argv[1:3]; Z = eval(sys.argv[3]); L = lambda f: (lambda a: np.where(a <= .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4))(np.asarray(Image.open(f).convert("RGB").resize((1500, 1001), Image.LANCZOS), float) / 255)
A, B = L(P), L(Q)
for n, (x0, y0, x1, y1) in Z.items(): a, b = A[y0:y1, x0:x1].reshape(-1, 3), B[y0:y1, x0:x1].reshape(-1, 3); print("%-14s photo %s  lum %.3f | nous %s  lum %.3f" % (n, np.round(np.median(a, 0), 3), np.median(a, 0) @ (.2126, .7152, .0722), np.round(np.median(b, 0), 3), np.median(b, 0) @ (.2126, .7152, .0722)))
