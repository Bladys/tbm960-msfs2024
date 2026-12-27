# le carreau de moquette (192 mm) se voit-il depuis le siege du fond ?  sol plat vu en perspective, moyenne par pixel (comme les niveaux reduits du jeu), sans ombre ; puis meme image au contraste pousse 6 fois
import numpy as np
from PIL import Image
from scipy import ndimage as nd
A = np.asarray(Image.open("refonte/porte6/src/mobilier/textures/TBM960_MOQUETTE_ALBD.png").convert("RGB")).astype(np.float32) / 255; L = A ** 2.2
for t in (6, 12, 25, 50, 96): g = nd.gaussian_filter(L.mean(-1), t / 2 / 192 * 2048 / 2, mode="wrap"); print("taches de %2d mm : contraste %.2f %% (ecart type), %.1f %% (extremes)" % (t, 100 * g.std() / g.mean(), 100 * np.ptp(g) / g.mean()))
M = [L]
while M[-1].shape[0] > 1: q = M[-1]; M.append((q[::2, ::2] + q[1::2, ::2] + q[::2, 1::2] + q[1::2, 1::2]) / 4)
W, H = 1200, 700; o = np.array([.27, .47 + .396, -5.8]); f = np.array([-.1, -.55, 1.0]); f /= np.linalg.norm(f); r = np.cross(f, (0, 1, 0)); r /= np.linalg.norm(r); u = np.cross(r, f); X, Y = np.meshgrid((np.arange(W) - W / 2) / 800, (H / 2 - np.arange(H)) / 800); d = f + X[..., None] * r + Y[..., None] * u; t = -o[1] / np.minimum(d[..., 1], -1e-3); p = o + d * t[..., None]; pas = t / 800 / np.sqrt(np.abs(d[..., 1]) / np.linalg.norm(d, axis=-1)) * 1.0; lod = np.clip(np.log2(np.maximum(pas / (.192 / 2048), 1)), 0, 11); im = np.zeros((H, W, 3), np.float32)
for i in range(12):
    w = np.clip(1 - np.abs(lod - i), 0, 1)[..., None]; q = M[i]; n = len(q); a, b = ((p[..., 0] / .192) % 1 * n), ((p[..., 2] / .192) % 1 * n); a0, b0 = np.floor(a - .5), np.floor(b - .5); fa, fb = (a - .5 - a0)[..., None], (b - .5 - b0)[..., None]; g = lambda y, x: q[y.astype(int) % n, x.astype(int) % n]; im += w * ((g(b0, a0) * (1 - fa) + g(b0, a0 + 1) * fa) * (1 - fb) + (g(b0 + 1, a0) * (1 - fa) + g(b0 + 1, a0 + 1) * fa) * fb)
im[p[..., 2] > .5] = im.mean(); s = lambda x: Image.fromarray((np.clip(x, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8)); m = L.mean((0, 1)); R = Image.new("RGB", (W * 2, H)); R.paste(s(im * 2.2), (0, 0)); R.paste(s(np.clip(m + (im - m) * 6, 0, 1) * 2.2), (W, 0)); R.save("refonte/porte6/img/mobilier/_damier.jpg", quality=90)
