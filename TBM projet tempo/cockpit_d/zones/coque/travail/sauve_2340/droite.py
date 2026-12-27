"""droite.py : photo calee redressee (sans distorsion) sur la camera de l'apercu, pour superposer nos formes."""
import numpy as np, cam, apercu as A
from PIL import Image
from scipy.ndimage import map_coordinates
def redresse(k="D", L=1500, f=None):
    K, _, _, r = A.camera_photo(k); H = int(L / r); o, a, d, g = K[:3].astype(float), K[3:6].astype(float), K[6:9].astype(float), float(K[9]); h = np.cross(d, a); yy, xx = np.mgrid[0:H, 0:L]; V = a + d * (((xx + .5) / L * 2 - 1) * g * L / H)[..., None] + h * ((1 - (yy + .5) / H * 2) * g)[..., None]; q = cam.proj(k, (o + V.reshape(-1, 3) * 40)); P = np.asarray(cam.photo(k)).astype(np.float32); O = np.stack([map_coordinates(P[..., c], [q[:, 1] - .5, q[:, 0] - .5], order=1, mode="nearest") for c in range(3)], 1).reshape(H, L, 3); im = Image.fromarray(O.clip(0, 255).astype(np.uint8)); im.save(f or "images/droite_%s.png" % k); return im
if __name__ == "__main__":
    import sys
    for k in sys.argv[1:] or ["D"]: print(k, redresse(k).size)
