import numpy as np
from PIL import Image
import avion as A, vecteur as V
D = A.RAC + "/archive/Raystudio-TBM960-Black-Edition/02_Textures_4K/"


def superpose(img, blancs, rouges, f, nom):
    x = np.asarray(img.convert("RGB")).astype(np.float32); H, W = x.shape[:2]; b, r = V.masque(blancs, W, H, f), V.masque(rouges, W, H, f) if rouges else np.zeros((H, W), np.float32); y = np.zeros_like(x); y += b[..., None] * [235, 235, 235] + r[..., None] * [212, 8, 37]
    m = x.max(2) > 110; n = (b + r) > .5; print(nom, "recouvrement (IoU) %.3f" % ((m & n).sum() / (m | n).sum())); o = x * .55; o[..., 1] += 110 * (b + r)
    Image.fromarray(np.concatenate([x, y, np.clip(o, 0, 255)]).astype(np.uint8)).save(A.TRAVAIL + "/ctrl_%s.png" % nom)


i = Image.open(D + "01_Fuselage_gauche.png").convert("RGB").crop((880, 2230, 1430, 2300)).resize((1500, 191), Image.BICUBIC); b, r = V.raystudio(); superpose(i, b, r, lambda q: np.c_[13 + 1.4 * q[:, 0], 163 - 1.4 * q[:, 1]], "raystudio")
i = Image.open(D + "05_Derive_gauche.png").convert("RGB").crop((1450, 1700, 3250, 2950)).resize((1500, 1042), Image.BICUBIC); b, r = V.logo(); superpose(i, b, r, lambda q: np.c_[116 + 8.05 * q[:, 0], 900 - 8.05 * q[:, 1]], "logo")
i = Image.open(D + "06_Derive_droite.png").convert("RGB").crop((1050, 3080, 2880, 3620)).resize((1500, 443), Image.BICUBIC)
b, L = V.immat(); superpose(i, b, [], lambda q: np.c_[50 + 3.3 * q[:, 0], 390 - 3.3 * q[:, 1]], "immat")
