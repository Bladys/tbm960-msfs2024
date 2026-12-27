"""silhouette orthographique du maillage construit, posee a l'echelle sur les gabarits en millimetres"""
import numpy as np; from PIL import Image, ImageDraw
D = r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/mecavolet/"; Z = np.load(D + "maille.npz")
def masque(n, T, taille, ech=2):
    im = Image.new("L", (taille[0] * ech, taille[1] * ech), 0); d = ImageDraw.Draw(im); P = T(Z[n][:, 0], Z[n][:, 1]); P = np.stack(P, 1) * ech
    for t in Z[n + "__t"]: d.polygon([tuple(P[i]) for i in t], fill=255)
    return np.array(im.resize(taille, Image.LANCZOS)) > 127
from scipy import ndimage as N
for f, T, k, s in (("g_int", lambda s, h: (696 + 1.738 * s, 1165 - 1.738 * h), "I", 1.738), ("g_ext", lambda s, h: (850 + 3 * s, 1160 - 3 * h), "E", 3.0)):
    im = Image.open(D + "ref/" + f + ".png").convert("RGB"); a = np.array(im).astype(float); print(f, im.size)
    for n, c in (("RAIL_" + k, (255, 0, 0)), ("CHARIOT_" + k, (0, 90, 255))):
        m = masque(n, T, im.size); b = m & ~N.binary_erosion(m, iterations=1); a[N.binary_dilation(b, iterations=0 if False else 1) if s > 2 else b] = c
    Image.fromarray(a.astype("uint8")).save(D + "vues/G_" + k + ".png")
