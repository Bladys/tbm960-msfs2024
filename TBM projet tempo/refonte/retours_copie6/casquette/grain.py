# -*- coding: utf-8 -*-
"""grain.py : carreau de detail du dessus de planche (CASQUETTE) : similicuir mat a petits galets arrondis de 1,7 mm (FICHE point 9 : 1,5 a 2 mm), sillons doux, relief faible, sans direction. Ecrit grain/TBM960_DETAIL_CASQUETTE_NORM.png (normale DirectX, 96 mm, 2048 px). Version d'avant : grain_v1.py (cellules anguleuses de 0,95 mm)."""
import sys, os, numpy as np; from PIL import Image; from scipy import ndimage as nd; sys.dont_write_bytecode = True
sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/commun"); import details as D
COTE, PAS, FORCE = 96.0, 1.7, float(os.environ.get("GRAIN_FORCE", 1.0))
def grain():
    c = D.Carreau(COTE, 2048, 37); px = COTE / 2048; d, b, i = c.cellules(PAS, .09, jeu=.62); r = np.random.default_rng(8); q = r.random(int(i.max()) + 1)[i]
    ray = .5 * PAS * (1.02 + .16 * (q - .5)); g = np.clip(1 - (d / ray) ** 2, 0, 1) ** .62; m = np.clip(b / .20, 0, 1); m = m * m * (3 - 2 * m)      # galet a courbes de niveau rondes ; le creux s'elargit entre trois galets
    h = nd.gaussian_filter(g * (.35 + .65 * m), .13 / px, mode="wrap"); return c, (FORCE * .125 * h).astype(np.float32)
if __name__ == "__main__":
    c, h = grain(); N = c.normale(h); os.makedirs("grain", exist_ok=True); Image.fromarray(np.round((N * .5 + .5) * 255).astype(np.uint8)).save("grain/TBM960_DETAIL_CASQUETTE_NORM.png"); np.save("reprise/grain_h.npy", h)
    print("pente moyenne", np.degrees(np.arccos(N[:, :, 2])).mean().round(1), "deg, p99", np.percentile(np.degrees(np.arccos(N[::4, ::4, 2])), 99).round(1), "; creux mm", np.percentile(h, [1, 99]).round(3), "; pente x y", N[:, :, 0].std().round(3), N[:, :, 1].std().round(3))
    f = np.abs(np.fft.fft2(h - h.mean())) ** 2; k = np.fft.fftfreq(2048) * 2048 / COTE; kx, ky = np.meshgrid(k, k); rr = np.hypot(kx, ky); e = np.arange(.25, 3, .05); p = np.array([f[(rr >= a) & (rr < a + .05)].mean() for a in e]); m = rr < 3
    print("pic du spectre : un galet tous les", (1 / (e[p.argmax()] + .025)).round(2), "mm ; anisotropie", ((f * kx ** 2)[m].sum() / (f * ky ** 2)[m].sum()).round(3))
