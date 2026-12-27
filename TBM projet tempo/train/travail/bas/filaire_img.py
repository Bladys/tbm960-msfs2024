# filaire_img.py fichier.npz x0,x1,s0,s1 sortie.png [sens=1] [traits=1] : dessin du maillage vu suivant w
import sys, numpy as np
from PIL import Image, ImageDraw
A = sys.argv[1:]; q = np.load(A[0]); c, t = q["v"], q["t"]; x0, x1, s0, s1 = [float(k) for k in A[1].split(",")]; sens = float(A[3]) if len(A) > 3 else 1; tr = float(A[4]) if len(A) > 4 else 1; R = 1600 / (x1 - x0)
N = np.cross(c[t[:, 1]] - c[t[:, 0]], c[t[:, 2]] - c[t[:, 0]]); N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12)
im = Image.new("RGB", (1600, int((s1 - s0) * R)), "white"); dr = ImageDraw.Draw(im); idx = np.nonzero(N[:, 2] * sens > .02)[0]; z = c[t[idx]].mean(1)[:, 2] * sens
for i in idx[np.argsort(z)]:
    p = [((c[k, 0] - x0) * R, (s1 - c[k, 1]) * R) for k in t[i]]; g = int(70 + 170 * max(0, (N[i] @ np.array([-.35, .45, .82 * sens])))); dr.polygon(p, fill=(g, g, g), outline=(200, 30, 30) if tr else (g, g, g))
im.save(A[2]); print(len(idx), "triangles visibles sur", len(t))
