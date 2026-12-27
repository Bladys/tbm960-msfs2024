# -*- coding: utf-8 -*-
"""loupe.py ilot [cx cy l] : agrandit un morceau d'ilot des cartes en travail (couleur, normale, rugosite, eclairage rasant)."""
import sys, json
import numpy as np
from PIL import Image
T = "H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src/poste/sieges/travail/"


def rasant(nor, alb, orm, L=(-.55, .55, .63)):
    n = nor.astype(float) / 127.5 - 1; n[..., 1] *= -1; n /= np.linalg.norm(n, axis=-1, keepdims=True); L = np.array(L) / np.linalg.norm(L); d = np.clip(n @ L, 0, 1); h = L + np.array([0, 0, 1.0]); h /= np.linalg.norm(h); r = orm[..., 1] / 255.0; p = 2 / np.maximum(r, .05) ** 4; s = np.clip(n @ h, 0, 1) ** p * (p + 8) / 60 * .05; a = (alb / 255.0) ** 2.2; c = a * (.22 * (orm[..., 0:1] / 255.0) + 1.05 * d[..., None]) + s[..., None]; return (np.clip(c, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8)


def morceau(x0, y0, l, h=None, z=1):
    h = h or l; q = (slice(y0, y0 + h), slice(x0, x0 + l)); a, o, n = (np.load(T + "peint_%s.npy" % k, mmap_mode="r")[q] for k in ("alb", "orm", "nor")); I = [rasant(n, a, o), a, n, o]; I = [Image.fromarray(np.asarray(i)).resize((l * z, h * z), Image.NEAREST if z > 1 else Image.LANCZOS) for i in I]; W = Image.new("RGB", (l * z * 2 + 4, h * z * 2 + 4)); [W.paste(i, ((k % 2) * (l * z + 4), (k // 2) * (h * z + 4))) for k, i in enumerate(I)]; return W


if __name__ == "__main__":
    import rangement as RG
    il = sys.argv[1]; UV = json.load(open(T + "rangement.json")); A, t = map(np.array, UV[il]); u, v, l = map(float, sys.argv[2:5]); q = A @ np.array([u, v]) + t; x, y = int(q[0] * 4096), int((1 - q[1]) * 4096); l = int(l); print(x, y); morceau(max(0, x - l // 2), max(0, y - l // 2), l, z=int(sys.argv[5]) if len(sys.argv) > 5 else 1).save(T + "loupe.jpg", quality=93)
