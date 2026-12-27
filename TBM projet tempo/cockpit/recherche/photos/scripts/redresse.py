# redresse.py <image> <sortie> <largeur> <hauteur> <x0 y0 x1 y1 en % du cadre visibles> puis des couples "u v X Y"
# u, v = position en % du cadre (figure 7.9.3 du manuel) ; X, Y = pixel de la photo. Au moins 4 couples : homographie aux moindres carrés.
import sys, numpy as np
from PIL import Image
a = sys.argv
im = Image.open(a[1]).convert("RGB"); W, H = int(a[3]), int(a[4]); vx0, vy0, vx1, vy1 = map(float, a[5:9])
P = np.array([[float(t) for t in s.split()] for s in a[9:]])
A, b = [], []
for u, v, X, Y in P:
    A.append([u, v, 1, 0, 0, 0, -u*X, -v*X]); b.append(X)
    A.append([0, 0, 0, u, v, 1, -u*Y, -v*Y]); b.append(Y)
if len(P) == 3:   # affine
    A = [r[:6] for r in A]; h = np.linalg.lstsq(np.array(A), np.array(b), rcond=None)[0]; h = np.r_[h, 0, 0]
else: h = np.linalg.lstsq(np.array(A), np.array(b), rcond=None)[0]
M = np.r_[h, 1].reshape(3, 3)
r = [np.hypot(*(((M @ [u, v, 1])[:2] / (M @ [u, v, 1])[2]) - [X, Y])) for u, v, X, Y in P]
print("écart px :", [round(float(x), 1) for x in r])
S = np.array([[(vx1-vx0)/W, 0, vx0], [0, (vy1-vy0)/H, vy0], [0, 0, 1]])   # pixel de sortie -> %
C = M @ S; C = C / C[2, 2]
im.transform((W, H), Image.PERSPECTIVE, tuple(C.flatten()[:8]), Image.BICUBIC).save(a[2], quality=92)
