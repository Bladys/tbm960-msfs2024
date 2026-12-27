# largeur equivalente des joints sombres de l'aileron et du deporteur sur la photo DGA1372 (deux calages), en pouces : integrale du manque de lumiere en travers du trait
import sys, json; sys.path[:0] = ["C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile", "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/commun"]
sys.dont_write_bytecode = True
import numpy as np, cotes_aile as G
from PIL import Image, ImageDraw
from scipy.ndimage import map_coordinates
C = json.load(open("C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/critique/cams_crit.json"))
def proj(c, X):
    d = (np.asarray(X, float) - np.array(c["pos"])) @ np.array(c["R"]).T; u = d[..., :2] / d[..., 2:3]; r2 = (u ** 2).sum(-1, keepdims=True); u = u * (1 + c.get("k1", 0) * r2); return c["f"] * u + [c["cx"], c["cy"]]
def P(x, a): return np.stack([x, G.y_haut(x, a), a], -1)
def lignes():
    x = np.linspace(203, 238.5, 72); yield "aileron, joint avant dessus", x, G.AILERON_H(x)
    x = np.linspace(203, 238.5, 72); yield "compensateur, charniere", x, G.TAB_H(x)
    x = np.linspace(163, 195, 50); yield "deporteur, bord avant", x, G.SPOILER_AV(x)
    x = np.linspace(150, 195, 60); yield "deporteur, bord arriere", x, G.SPOILER_AR(x)
if __name__ == "__main__":
    cam, img = sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None; c = C[cam]; im = np.asarray(Image.open(img or c["image"]).convert("RGB"), float); ech = im.shape[1] / c["w"]; lum = (im / 255) ** 2.2 @ [.2126, .7152, .0722]
    for nom, x, a in lignes():
        A, B, D = [proj(c, P(x, a + e)) * ech for e in (0, .5, -.5)]; n = B - D; k = np.linalg.norm(n, axis=1); n = n / k[:, None]; h = np.arange(-9, 9.01, .25) * ech; S = A[:, None] + h[None, :, None] * n[:, None]; Z = map_coordinates(lum, [S[..., 1], S[..., 0]], order=1); 
        # recale chaque profil sur son minimum pres du centre
        m = np.abs(h) < 4 * ech; j = np.array([np.nonzero(m)[0][z[m].argmin()] for z in Z]); dec = h[j]; R = np.array([np.interp(h, h - h[jj], z) for z, jj in zip(Z, j)]); p = np.median(R, 0); g = (h < -4 * ech) & (h > -8 * ech); d = (h > 4 * ech) & (h < 8 * ech); b0, b1 = np.median(p[g]), np.median(p[d]); base = np.interp(h, [-4 * ech, 4 * ech], [b0, b1]); w = np.abs(h) <= 4 * ech; man = np.clip(1 - p / base, 0, None); L = man[w].sum() * .25 * ech / np.median(k)
        print("%-30s echelle %.2f px/in  fond %.2f/%.2f  minimum %.2f (%.0f %% du fond)  largeur equivalente %.3f in  largeur a mi-hauteur %.2f px  decalage median %.2f px" % (nom, np.median(k), b0, b1, p[np.abs(h) < 1].min(), 100 * p[np.abs(h) < 1].min() / ((b0 + b1) / 2), L, (man > man.max() / 2)[w].sum() * .25 * ech, np.median(dec)))
