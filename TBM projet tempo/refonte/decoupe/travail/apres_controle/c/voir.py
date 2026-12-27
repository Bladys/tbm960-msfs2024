from raster import *
from PIL import Image, ImageDraw
import time
LUM = np.array((.4, .8, .45)); LUM /= np.linalg.norm(LUM)
def image(s, ib, hol=None, eye=None):
    H, W = ib.shape; img = np.zeros((H, W, 3), np.uint8); img[:] = (90, 130, 200)
    m = ib >= 0; t = ib[m]
    N = s.N[t]; N = N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-20)
    sh = .25 + .75 * np.abs(N @ LUM)
    col = np.array([(200, 200, 200)] * 1)[0]
    mats = s.mat[t]; base = np.full((len(t), 3), 200.0)
    for nm, c in (("TBM960_CABINE", (190,165,130)), ("TBM960_OUVRANTS", (170,200,170)), ("TBM960_FUSELAGE_AV", (220,220,220)), ("TBM960_FUSELAGE_AR", (215,205,220)), ("TBM960_EMPENNAGE", (220,210,190)), ("TBM960_HUBLOTS", (60,70,90)), ("TBM960_PARE_BRISE", (60,70,90))):
        base[mats == nm] = c
    img[m] = (base * sh[:, None]).astype(np.uint8)
    if hol is not None: img[hol] = (255, 0, 255)
    return Image.fromarray(img)
if __name__ == "__main__":
    t = time.time(); r = Scene(refg()); n = Scene(newg())
    print(len(r.X), len(n.X), time.time() - t)
    for name, eye, look, tan in [("cab_ar", (0, .45, -3.2), (0, -.3, -1), 1.0), ("ext_g", (6, 1.0, -3.5), (-1, -.12, -0.05), .55)]:
        t = time.time(); zr, ir = render(r, eye, look, tan, 900, 700, mask=~r.blend); zn, inw = render(n, eye, look, tan, 900, 700, mask=~n.blend)
        h = holes(zr, zn); print(name, "rendu", time.time() - t, "pixels troues", int(h.sum()), "nouveau devant", int(holes(zn, zr).sum()))
        a = image(r, ir); b = image(n, inw, h); c = Image.new("RGB", (1800, 700)); c.paste(a, (0, 0)); c.paste(b, (900, 0)); c.save(name + ".png")
