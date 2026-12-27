import sys; sys.path.insert(0, ".")
import numpy as np, photos as PH, cales as CA, math
from PIL import Image, ImageDraw
from cotes import *
Image.MAX_IMAGE_PIXELS = None
IMG = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit/recherche/photos/images/"
def face(im, L=62, k=8., z=0.):
    """face arriere redressee, vue de face, centree sur le selecteur"""
    n = int(2 * L * k); x = (np.arange(n) + .5) / k - L; X, Y = np.meshgrid(x, -x); P = np.stack([X.ravel(), Y.ravel(), np.full(X.size, z)], 1); H = app(M_FACE, P)
    if im in "EDBAF": q = PH.proj(im, H); I = np.asarray(Image.open(PH.C + PH.FIC[im]).convert("RGB")).astype(float)
    else: q = CA.proj2(im, H); I = np.asarray(Image.open(CA.BASE + CA.PTS[im][0]).convert("RGB")).astype(float)
    i, j = np.clip(q[:, 1], 0, I.shape[0] - 1.01), np.clip(q[:, 0], 0, I.shape[1] - 1.01); a, b = i.astype(int), j.astype(int); f, g = (i - a)[:, None], (j - b)[:, None]; A = (I[a, b] * (1 - f) + I[a + 1, b] * f) * (1 - g) + (I[a, b + 1] * (1 - f) + I[a + 1, b + 1] * f) * g; return Image.fromarray((255 * (A.reshape(n, n, 3) / 255) ** (1 / 1.4)).astype(np.uint8))
def grad(I, L=62, k=8.):
    d = ImageDraw.Draw(I); c = L * k
    for r in (39.9, 51.5): d.ellipse((c - r * k, c - r * k, c + r * k, c + r * k), outline="yellow")
    for a in range(0, 360, 10): t = math.radians(a); d.line((c + 53 * k * math.sin(t), c - 53 * k * math.cos(t), c + 56 * k * math.sin(t), c - 56 * k * math.cos(t)), fill="cyan"); d.text((c + 59 * k * math.sin(t) - 8, c - 59 * k * math.cos(t) - 5), str(a), fill="cyan") if a % 30 == 0 else None
    return I
if __name__ == "__main__":
    W = Image.new("RGB", (992 * 2, 992))
    for i, im in enumerate(sys.argv[1]): W.paste(grad(face(im)), (992 * i, 0))
    W.save("../brouillon/face_%s.jpg" % sys.argv[1], quality=90)
