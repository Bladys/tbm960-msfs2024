# superpose une prise MS3506 (embase, coque) supposee a la photo LVYd agrandie
import sys; sys.path.insert(0, "."); sys.path.insert(0, "../../src"); sys.dont_write_bytecode = True
from camera import *
from PIL import Image, ImageDraw, ImageEnhance
import mouv_fus_coffre as K
cam = charge("LVYd_j"); X0, Y0, X1, Y1, k = 725, 485, 805, 605, 11
im = Image.open("../../recherche/videos/stills/LVYd.jpg").convert("RGB").crop((X0, Y0, X1, Y1)); im = ImageEnhance.Brightness(im).enhance(1.8).resize(((X1 - X0) * k, (Y1 - Y0) * k), Image.LANCZOS)
def ovale(l, h, n=48):
    r = h / 2; t = np.linspace(-np.pi / 2, np.pi / 2, n // 2); d = np.stack([l / 2 - r + r * np.cos(t), r * np.sin(t)], 1); return np.r_[d, -d, d[:1]]
def trace(essais):
    P = Image.new("RGB", (im.width * len(essais) + 6 * len(essais), im.height)); 
    for q, (C, Z, roul) in enumerate(essais):
        i = im.copy(); D = ImageDraw.Draw(i); Z = np.array(Z, float); Z /= np.linalg.norm(Z); X = np.array([1.0, 0, 0]); X = X - (X @ Z) * Z; X /= np.linalg.norm(X); Y = np.cross(Z, X); c, s = np.cos(np.radians(roul)), np.sin(np.radians(roul)); X, Y = c * X + s * Y, -s * X + c * Y; C = np.array(C, float)
        def L(p, z, col):
            w = C + p[:, :1] * X + p[:, 1:] * Y + z * Z; uv = cam.proj(w); D.line([((u - X0) * k, (v - Y0) * k) for u, v in uv], fill=col, width=2)
        r = np.array([(-2.25, -.75), (2.25, -.75), (2.25, .75), (-2.25, .75), (-2.25, -.75)]); L(r, 0, (0, 255, 0)); L(r, .5, (0, 255, 0)); L(ovale(3.34, 1.906), .5, (255, 255, 0)); L(ovale(3.34, 1.906), 2.125, (255, 255, 0)); L(ovale(3.06, 1.5), 2.125, (255, 160, 0))
        T = K.CAPOT.point([(K.U_BAS, a) for a in (-67.1, -71.5)] + [(K.U_HAUT, a) for a in (-71.5, -67.1)] + [(K.U_BAS, -67.1)]); uv = cam.proj(T); D.line([((u - X0) * k, (v - Y0) * k) for u, v in uv], fill=(0, 200, 255), width=2); D.text((6, 6), "%s %s %s" % (np.round(C, 2), np.round(Z, 2), roul), fill=(255, 255, 255)); P.paste(i, (q * (im.width + 6), 0))
    P.thumbnail((2000, 1400)); P.save("cal/tmp_prise.jpg", quality=90); print(P.size)
if __name__ == "__main__": print("camera", np.round(cam.C if hasattr(cam, "C") else 0, 1)); trace(eval(sys.argv[1]))
