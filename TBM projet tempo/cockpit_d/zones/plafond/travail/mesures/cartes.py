"""Relit les trois cartes 4096 hors de Blender : taille, bornes, et par finition (passe NUM de la cuisson) teinte, rugosite, metal, occlusion et pente moyenne du relief."""
import json, sys, numpy as np
from PIL import Image
Image.MAX_IMAGE_PIXELS = None; T = "../travail/cuisson/"; S = "../sortie/texture/CKP_PLAFOND_"
j = json.load(open(T + "cuisson.json")); t = j["taille"]; h = t // 2; num = np.zeros((t, t), np.uint8)
for q in range(4): i, k = q % 2, q // 2; num[t - (k + 1) * h:t - k * h, i * h:(i + 1) * h] = np.asarray(Image.open(T + "NUM_%d.png" % q).convert("RGB"))[..., 0]
A, C, N = [np.asarray(Image.open(S + s + ".png").convert("RGB")) for s in ("ALBD", "COMP", "NORM")]
print("tailles", A.shape, C.shape, N.shape, "; couleur %d a %d" % (A.min(), A.max()), "; surface occupee %.1f %%" % (100 * (num > 0).mean()))
n = N.astype(np.float32) / 127.5 - 1; L = np.linalg.norm(n, axis=2); print("longueur des normales %.3f a %.3f" % (L.min(), L.max())); p = np.degrees(np.arccos(np.clip(n[..., 2] / L, 0, 1)))
for nom, i in sorted(j["finitions"].items(), key=lambda x: x[1]):
    m = num == i
    if m.sum() < 200: print("%-22s %8d px" % (nom, m.sum())); continue
    a, c = A[m], C[m]; print("%-22s %8d px  couleur %s (voulue %s)  rugosite %.2f (voulue %.2f)  metal %.2f  occlusion %.2f  pente mediane %.1f deg" % (nom, m.sum(), np.median(a, 0).astype(int).tolist(), list(j["F"][nom][0]) if nom in j["F"] else "?", np.median(c[:, 1]) / 255, j["F"][nom][1] if nom in j["F"] else 0, c[:, 2].mean() / 255, c[:, 0].mean() / 255, np.median(p[m])))
