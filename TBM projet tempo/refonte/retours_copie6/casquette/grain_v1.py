# -*- coding: utf-8 -*-
"""grain.py : carreau de detail du dessus de planche (CASQUETTE) : grain de cuir mat, cellules de 0,95 mm sans direction, relief moitie de celui du CUIR. Ecrit grain/TBM960_DETAIL_CASQUETTE_NORM.png (normale DirectX, 96 mm, 2048 px)."""
import sys, os, numpy as np; from PIL import Image; from scipy import ndimage as nd; sys.dont_write_bytecode = True
sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/commun"); import details as D
COTE = 96.0
def grain():
    c = D.Carreau(COTE, 2048, 37); d, b, i = c.cellules(.95, .16, jeu=.95); r = np.random.default_rng(8); q = r.random(int(i.max()) + 1)[i]; h = .046 * (1 - np.exp(-(b / .17) ** 1.5)) * (.75 + .5 * q) + .006 * c.bruit(2.6, k=1) + .0012 * c.bruit(.5, k=2); return c, 1.37 * nd.gaussian_filter(h, 1.5, mode="wrap").astype(np.float32)
if __name__ == "__main__":
    c, h = grain(); N = c.normale(h); os.makedirs("grain", exist_ok=True); Image.fromarray(np.round((N * .5 + .5) * 255).astype(np.uint8)).save("grain/TBM960_DETAIL_CASQUETTE_NORM.png"); print("pente rms x, y", N[:, :, 0].std().round(3), N[:, :, 1].std().round(3), "pente rms", np.degrees(np.arccos(N[:, :, 2])).mean().round(1), "deg ; creux mm", np.ptp(h).round(3)); f = np.abs(np.fft.fft2(h - h.mean())) ** 2; k = np.fft.fftfreq(2048) * 2048 / COTE; kx, ky = np.meshgrid(k, k); m = np.hypot(kx, ky) < 3; print("anisotropie du spectre", ((f * kx ** 2)[m].sum() / (f * ky ** 2)[m].sum()).round(3))
