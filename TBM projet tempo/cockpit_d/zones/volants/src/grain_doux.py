# -*- coding: utf-8 -*-
"""grain_doux.py [ecrit] : cuir des poignees adouci dans les passes deja cuites (NORMALE et AO), sans Blender, d'apres la photo 01b : grain a petits points et tres peu de plis.
Les plis d'avant sont affaiblis (K), un grain de cellules (1,5 a 2,2 mm) est pose a leur place ; coutures, lacage et bords ne changent pas. Passes d'origine gardees dans travail/cuisson_2512_plis.
Sans « ecrit » : apercu seulement. Avec « ecrit » : remplace les quarts de la passe, puis cuire.finit recompose les cartes."""
import json, os, shutil, sys
import numpy as np
from PIL import Image
from scipy import ndimage as ND
from scipy.spatial import cKDTree
Image.MAX_IMAGE_PIXELS = None
Z = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/volants/"; C = Z + "travail/cuisson/"; O = Z + "travail/cuisson_2512_plis/"; S = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/"
K, PXMM, PENTE = .15, 8.5, .075          # part des plis gardee ; pixels par mm sur le cuir ; pente moyenne du grain
SRC = O if os.path.isdir(O) else C
t = 4096; h = t // 2
def lit(p):
    a = np.zeros((t, t, 3), np.uint8)
    for q in range(4): i, k = q % 2, q // 2; a[t - (k + 1) * h:t - k * h, i * h:(i + 1) * h] = np.asarray(Image.open(SRC + "%s_%d.png" % (p, q)).convert("RGB"))
    return a
j = json.load(open(C + "cuisson.json")); fin = j["finitions"]; num = lit("NUM")[..., 0]; N = lit("NORMALE")
cuir, fil = num == fin["cuir_poignee"], num == fin["fil_poignee"]; zone = ND.binary_fill_holes(cuir | fil); lab, nb = ND.label(zone); T = ND.sum(zone, lab, range(1, nb + 1)); print("ilots de cuir", [(int(v), [s.start for s in ND.find_objects(lab)[i]], [s.stop for s in ND.find_objects(lab)[i]]) for i, v in enumerate(T) if v > 2000])
sst = lambda x: np.clip(x, 0, 1) ** 2 * (3 - 2 * np.clip(x, 0, 1))
df = ND.distance_transform_edt(~fil) / PXMM; db = ND.distance_transform_edt(zone) / PXMM; w = (sst((df - 2.6) / 1.6) * sst((db - 3.2) / 1.5) * zone).astype(np.float32)
n = N.astype(np.float32) / 127.5 - 1; n[..., 2] = np.maximum(n[..., 2], .05); p = n[..., :2] / n[..., 2:]; m = zone.astype(np.float32)
fl = lambda a, s: ND.gaussian_filter(a * m, s) / np.maximum(ND.gaussian_filter(m, s), 1e-3)
rg = np.random.default_rng(960); H_ = np.zeros((t, t), np.float32)
for i, v in enumerate(T):
    if v < 2000: continue
    s = ND.find_objects(lab)[i]; ny, nx = [q.stop - q.start for q in s]; L = np.array([ny, nx]) / PXMM; pts = rg.uniform(0, 1, (int(L[0] * L[1] / 2.9), 2)) * L
    for _ in range(4): d, k = cKDTree(pts).query(pts, k=7); pts = np.clip(pts + .33 * (pts[:, None] - pts[k[:, 1:]]).mean(1), 0, L)
    br = lambda e: (lambda z: z / z.std())(ND.gaussian_filter(rg.standard_normal((ny, nx)), e * PXMM)); Y, X = np.mgrid[:ny, :nx] / PXMM; Y, X = Y + .22 * br(.8), X + .22 * br(.8); d, k = cKDTree(pts).query(np.c_[Y.ravel(), X.ravel()], k=2, workers=2); b = ((d[:, 1] - d[:, 0]) / 2).reshape(ny, nx); H_[s] = np.where(lab[s] == i + 1, ND.gaussian_filter(sst(b / .55), .10 * PXMM) * (.72 + .28 * rg.random(len(pts)))[k[:, 0]].reshape(ny, nx) * (1 + .08 * np.clip(br(6), -2, 2)), 0)
H_ = ND.gaussian_filter(H_, .12 * PXMM); g = np.stack([-ND.sobel(H_, 1), -ND.sobel(H_, 0)], -1) / 8; f = w > .9; g *= PENTE / np.sqrt((g[f] ** 2).sum(-1).mean())
q = p.copy()
for c in (0, 1): bas = fl(p[..., c], 1.3 * PXMM); r = p[..., c] - bas; q[..., c] = bas + r * (1 - (1 - K) * w) + g[..., c] * w
rms = lambda a: float(np.sqrt((a[f] ** 2).sum(-1).mean())); print("pente avant %.3f, apres %.3f ; part de cuir retouchee %.0f %%" % (rms(p - np.stack([fl(p[..., c], 1.3 * PXMM) for c in (0, 1)], -1)), rms(q - np.stack([fl(q[..., c], 1.3 * PXMM) for c in (0, 1)], -1)), 100 * f.sum() / zone.sum()))
v = np.concatenate([q, np.ones((t, t, 1), np.float32)], -1); v /= np.linalg.norm(v, axis=2)[..., None]; R = np.where(w[..., None] > 0, np.clip((v + 1) * 127.5 + .5, 0, 255), N).astype(np.uint8)
if "ecrit" in sys.argv:
    if not os.path.isdir(O): shutil.copytree(C, O)
    for k in range(4):
        a, b = k % 2, k // 2; Image.fromarray(R[t - (b + 1) * h:t - b * h, a * h:(a + 1) * h]).save(C + "NORMALE_%d.png.neuf" % k, "PNG"); os.replace(C + "NORMALE_%d.png.neuf" % k, C + "NORMALE_%d.png" % k)
    A = np.asarray(Image.open(O + "AO_0.png").convert("RGB")).astype(np.float32); e = t // A.shape[0]; wm, mm = w[::e, ::e], m[::e, ::e]; a = A[..., 0]; s = 1.6 * PXMM / e; bas = ND.gaussian_filter(a * mm, s) / np.maximum(ND.gaussian_filter(mm, s), 1e-3); a = np.where(wm > 0, bas + (a - bas) * (1 - (1 - K) * wm), a); Image.fromarray(np.repeat(np.clip(a + .5, 0, 255).astype(np.uint8)[..., None], 3, 2)).save(C + "AO_0.png.neuf", "PNG"); os.replace(C + "AO_0.png.neuf", C + "AO_0.png"); print("passes ecrites")
s = ND.find_objects(lab)[int(np.argmax(T))]; vues = []
for a in (N, R):
    c = a[s].astype(np.float32) / 127.5 - 1; c /= np.linalg.norm(c, axis=2)[..., None]; l = np.array([.45, .35, .82]); l /= np.linalg.norm(l); hv = l + [0, 0, 1]; hv /= np.linalg.norm(hv); vues.append(np.clip(45 + 60 * np.clip(c @ l, 0, 1) + 150 * np.clip(c @ hv, 0, 1) ** 24, 0, 255))
im = Image.fromarray(np.concatenate(vues, 1).astype(np.uint8)); im.thumbnail((2000, 1100)); im.save(S + "grain_doux.png"); print(im.size)
