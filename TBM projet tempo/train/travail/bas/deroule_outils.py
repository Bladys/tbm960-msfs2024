import numpy as np
def bil(im, u, v):
    h, w = im.shape[:2]; u = np.clip(u, 0, w - 1.01); v = np.clip(v, 0, h - 1.01); i, j = u.astype(int), v.astype(int); a, b = (u - i)[..., None], (v - j)[..., None]
    return im[j, i] * (1 - a) * (1 - b) + im[j, i + 1] * a * (1 - b) + im[j + 1, i] * (1 - a) * b + im[j + 1, i + 1] * a * b
