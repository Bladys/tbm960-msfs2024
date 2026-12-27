"""Tube droit ajuste (anneaux, coupe de sortie) dessine sur N961PG et sur les images de la video."""
import sys
from droit_fit2 import *
from PIL import Image, ImageDraw
v = np.load("droit_fit2.npy"); p = v[:9]; A = anneaux(axe(p, 35.5), *sect(p), pas=.8) * [-1, 1, 1]
def trace(im, z, o, L):
    d = ImageDraw.Draw(im)
    for q, c, w in L: d.line([tuple((np.array(u) - o) * z) for u in q], fill=c, width=w)
    return im
def pg(ds, sortie, z=3.0, marge=50):
    B = bord(anneaux(axe(p, 35.5), *sect(p), pas=.8), coupe(ds)) * [-1, 1, 1]; r = proj("n961pg", A.reshape(-1, 3)).reshape(A.shape[:2] + (2,)); b = proj("n961pg", B); x0, y0 = r.min((0, 1)) - marge; x1, y1 = r.max((0, 1)) + marge; x0, y0 = int(x0), int(y0)
    im = Image.open(os.path.join(ICI, "../fuselage/pointage/photos/n961pg.jpg")).convert("RGB").crop((x0, y0, int(x1), int(y1))); im = im.resize((int(im.width * z), int(im.height * z)), Image.LANCZOS).point(lambda q: min(255, int(255 * (q / 255) ** .7)))
    L = [(np.vstack([q, q[:1]]), "#00ff40", 1) for q in r[::4]] + [(np.vstack([b, b[:1]]), "#ff30ff", 2)]; trace(im, z, np.array([x0, y0]), L); d = ImageDraw.Draw(im)
    for u in range(x0 // 20 * 20 + 20, int(x1), 20): d.line(((u - x0) * z, 0, (u - x0) * z, 8), fill="#ffff00"); d.text(((u - x0) * z + 1, 8), str(u), fill="#ffff00")
    for w in range(y0 // 20 * 20 + 20, int(y1), 20): d.line((0, (w - y0) * z, 8, (w - y0) * z), fill="#ffff00"); d.text((10, (w - y0) * z - 5), str(w), fill="#ffff00")
    im.save(sortie, quality=92); print(sortie, im.size)
if __name__ == "__main__":
    pg(float(v[9]), "r3/ext/td_pg.jpg")
    for ds in (-1.83, -3): 
        B = bord(anneaux(axe(p, 35.5), *sect(p), pas=.8), coupe(ds)) * [-1, 1, 1]; print(ds, "coins sortie (x, s, y) :", [tuple(np.round((q[0], A_S - q[2], q[1]), 1)) for q in B[::6]])
