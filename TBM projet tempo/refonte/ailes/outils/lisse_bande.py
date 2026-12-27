# -*- coding: utf-8 -*-
"""lisse_bande.py <dossier aile> [essai] : au pied du winglet la peau est presque a plat ; le bord bas de la virgule rouge (une hauteur constante vue de cote) y tombe en marches d'un ou deux pixels.
La couverture rouge est retrouvee pixel par pixel, adoucie dans la planche puis reserree, seulement la ou la hauteur (3e valeur de la position, repere Blender) < 10.5 in ; la patine reste. A lancer apres la peinture, avant la pose. ALBD et COMP. Se relance sans dommage."""
import sys, os, numpy as np
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
D = sys.argv[1]; ESSAI = "essai" in sys.argv; T = D + "/projet/texture/TBM960_AILE_"
def flou(a, s):
    r = int(3 * s) + 1; g = np.exp(-.5 * (np.arange(-r, r + 1) / s) ** 2); g /= g.sum()
    for ax in (0, 1): a = np.apply_along_axis(lambda v: np.convolve(np.pad(v, r, "edge"), g, "valid"), ax, a)
    return a
P = np.load([D + "/" + f for f in os.listdir(D) if f.lower() in ("aile_position.npy", "w_position.npy")][0], mmap_mode="r")[::-1]; print("position", P.shape, P.dtype)
im = Image.open(T + "ALBD.png"); A = np.asarray(im).astype(np.float32); rouge = (A[..., 0] > 120) & (A[..., 1] < 70) & (A[..., 2] < 80)
n = 0; C = np.asarray(Image.open(T + "COMP.png")).astype(np.float32).copy(); A = A.copy(); q = A.shape[0] // C.shape[0]
from collections import deque
vu = np.zeros((64, 64), bool); B = rouge.reshape(64, 64, 64, 64).any((1, 3)) if A.shape[0] == 4096 else None
for j0, i0 in np.argwhere(B):
    if vu[j0, i0]: continue
    F = deque([(j0, i0)]); vu[j0, i0] = True; L = []
    while F:
        j, i = F.popleft(); L.append((j, i))
        for b, a in ((j + dj, i + di) for dj in (-1, 0, 1) for di in (-1, 0, 1)):
            if 0 <= b < 64 and 0 <= a < 64 and B[b, a] and not vu[b, a]: vu[b, a] = True; F.append((b, a))
    L = np.array(L); y0, x0 = np.maximum(L.min(0) * 64 - 64, 0); y1, x1 = np.minimum(L.max(0) * 64 + 128, 4096); s = np.s_[y0:y1, x0:x1]; a = A[s]; m = rouge[s]
    if m.sum() < 1500: continue
    Y = np.asarray(P[s][..., 2], np.float32)
    R = np.median(a[m], 0)[:3]; loin = flou(m.astype(np.float32), 3) < .01; S = np.median(a[loin], 0)[:3]; d = R - S; k = np.clip(((a[..., :3] - S) @ d) / (d @ d), 0, 1); k2 = np.clip((flou(k, 3.5) - .5) * 5.5 + .5, 0, 1)
    bas = flou(((Y > 5) & (Y < 10.5)).astype(np.float32), 4); dk = (k2 - k) * np.clip(bas, 0, 1); print("bloc", y0, x0, a.shape[:2], "rouge", int(m.sum()), "pixels changes", int((np.abs(dk) > .05).sum()), "y", float(Y[m].min()), float(Y[m].max())); n += 1
    A[s][..., :3] = np.clip(a[..., :3] + dk[..., None] * d, 0, 255)
    sc = np.s_[y0 // q:y1 // q, x0 // q:x1 // q]; c = C[sc]; mm = k[::q, ::q][:c.shape[0], :c.shape[1]]; cr, cs = np.median(c[mm > .95], 0), np.median(c[loin[::q, ::q][:c.shape[0], :c.shape[1]]], 0); C[sc] = np.clip(c + dk[::q, ::q][:c.shape[0], :c.shape[1], None] * (cr - cs) * np.array([0, 1, 1][:c.shape[2]]), 0, 255)
suf = "_essai.png" if ESSAI else ".png"
Image.fromarray(np.round(A).astype(np.uint8)).save(T + "ALBD" + suf); Image.fromarray(np.round(C).astype(np.uint8)).save(T + "COMP" + suf); print("BANDE LISSEE :", n, "blocs")
