# homographie figure 7.9.3 (pixels de c/p803_c.jpg) -> photo maîtresse, d'après les gravures ; écrit c/dj_h.npy et une vue redressée
import numpy as np, sys
from PIL import Image
def photo(px, py):   # pixel de c/disj_r1.jpg -> pixel de la photo
    u = -5 + px*105/1800; v = -18 + py*118/1900
    return 3787.5 + u/100*282.5 - v/100*62.5, 2706 + u/100*301 + v/100*464
C = [ # figure x, y ; vue r1 x, y
 (381,481,390,355),(487,480,537,355),(698,480,845,360),(808,480,1005,365),(918,483,1175,370),(1022,483,1352,370),(1134,484,1535,375),(1224,480,1730,375),
 (383,846,368,745),(491,844,510,757),(703,843,820,775),(813,842,980,785),(914,844,1145,790),
 (592,995,645,980),(808,992,960,1000),(917,992,1127,1017),(1122,996,1487,1045)]
A, b = [], []
for u, v, x, y in C:
    X, Y = photo(x, y)
    A += [[u, v, 1, 0, 0, 0, -u*X, -v*X], [0, 0, 0, u, v, 1, -u*Y, -v*Y]]; b += [X, Y]
h = np.linalg.lstsq(np.array(A, float), np.array(b), rcond=None)[0]; H = np.r_[h, 1].reshape(3, 3)
for u, v, x, y in C:
    p = H @ [u, v, 1]; p = p[:2]/p[2]; q = photo(x, y); print(u, v, "écart photo px %.1f %.1f" % (p[0]-q[0], p[1]-q[1]))
np.save("c/dj_h.npy", H)
def vue(sortie, x0, y0, x1, y1, k):
    W, Hh = int((x1-x0)*k), int((y1-y0)*k); S = np.array([[1/k, 0, x0], [0, 1/k, y0], [0, 0, 1]]); M = H @ S; M /= M[2, 2]
    im = Image.open("img/tbmaero/dashboard-2022-retouches-RVB.jpg").convert("RGB"); im.transform((W, Hh), Image.PERSPECTIVE, tuple(M.flatten()[:8]), Image.BICUBIC).save(sortie, quality=92); print(sortie, W, Hh)
if __name__ == "__main__":
    vue("c/dj_v.jpg", 40, 150, 1320, 1850, 1.15)
