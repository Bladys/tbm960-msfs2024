# pas de la tole perforee : redressement dans le plan y = 7,5 et autocorrelation
from camera import *
from PIL import Image
from scipy import ndimage as ND
cam = charge("LVYd_j"); im = np.asarray(Image.open("../../recherche/videos/stills/LVYd.jpg").convert("L"), float); K_ = 40
for nom, x0, x1, a0, a1 in (("zone 2", 13.6, 7.4, -84.6, -88.4), ("zone 1", 13.6, 7.4, -78.8, -81.0), ("zone 2 fond", 6.0, 1.0, -85.0, -88.0)):
    X, A_ = np.meshgrid(np.arange(x1, x0, 1 / K_), np.arange(a1, a0, 1 / K_), indexing="ij"); uv = cam.proj(np.stack([X.ravel(), np.full(X.size, 7.5), A_.ravel()], 1)); g = ND.map_coordinates(im, [uv[:, 1], uv[:, 0]], order=3).reshape(X.shape); g -= ND.gaussian_filter(g, .5 * K_); g /= ND.gaussian_filter(np.abs(g), .6 * K_) + 3
    f = np.fft.fft2(g, (512, 512)); ac = np.fft.fftshift(np.fft.ifft2(np.abs(f) ** 2).real); ac /= ac.max(); c = 256; R = []
    mx = ND.maximum_filter(ac, 5) == ac
    for i, j in zip(*np.nonzero(mx & (ac > .10))): R.append((round(float(ac[i, j]), 2), round((i - c) / K_, 3), round((j - c) / K_, 3)))
    R = [r for r in sorted(R, reverse=True) if r[1] >= 0][:14]; print(nom, "(force, dx, da) :", R); Image.fromarray(np.uint8(np.clip(g * 40 + 128, 0, 255))).resize((g.shape[1] * 3, g.shape[0] * 3)).save("cal/perfo_%s.png" % nom.replace(" ", ""))
