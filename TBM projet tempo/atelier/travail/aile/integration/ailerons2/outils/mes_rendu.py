# meme mesure que mes_joint.py, sur un rendu fait par la camera de la photo : <rendu> <x0,y0,x1,y1 du cadre> [camloc]
import sys, json; sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/ailerons2/outils"); sys.dont_write_bytecode = True
import numpy as np, mes_joint as MJ
from PIL import Image
from scipy.ndimage import map_coordinates, gaussian_filter
c = json.load(open(MJ.__file__.rsplit("outils", 1)[0] + "outils/" + (sys.argv[3] if len(sys.argv) > 3 else "camloc_dga.json"))); x0, y0, x1, y1 = [float(v) for v in sys.argv[2].split(",")]
def mesure(im, k, o, nom, x, a, L=5.0):
    s = im / 255; l = np.where(s <= .04045, s / 12.92, ((s + .055) / 1.055) ** 2.4) @ [.2126, .7152, .0722]; A, B, D = [(MJ.proj(c, MJ.P(x, a + e)) - o) * k for e in (0, .5, -.5)]; n = B - D; q = np.linalg.norm(n, axis=1); n = n / q[:, None]; h = np.arange(-9, 9.01, .125) * k; S = A[:, None] + h[None, :, None] * n[:, None]; Z = map_coordinates(l, [S[..., 1], S[..., 0]], order=1, mode="nearest"); m = np.abs(h) < 4 * k; j = np.array([np.nonzero(m)[0][z[m].argmin()] for z in Z]); R = np.array([np.interp(h, h - h[jj], z) for z, jj in zip(Z, j)]); p = np.median(R, 0); g = (h < -(L + .5) * k) & (h > -(L + 3.5) * k); d = (h > (L + .5) * k) & (h < (L + 3.5) * k); b = np.interp(h, [-L * k, L * k], [np.median(p[g]), np.median(p[d])]); w = np.abs(h) <= L * k; man = 1 - p / b; print("%-30s largeur equivalente %.3f in, minimum %.2f du fond, echelle %.1f px/in" % (nom, man[w].sum() * .125 * k / np.median(q), (p / b)[w].min(), np.median(q)))
c.setdefault("cx", c["w"] / 2); c.setdefault("cy", c["h"] / 2)
im = np.asarray(Image.open(sys.argv[1]).convert("RGB"), float); k = im.shape[1] / (x1 - x0)
for nom, x, a in MJ.lignes(): mesure(im, k, np.array([x0, y0]), nom, x, a)
