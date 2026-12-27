# -*- coding: utf-8 -*-
"""levier exterieur poli de la porte de cabine : patine avant et apres sur les cartes deja cuites (lecture seule)"""
import sys, os, importlib, numpy as np
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
R = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/"; T = R + "travail_fus/"; nom = "ouvrants"
ORDRE = open(T + "finitions_ordre.txt", encoding="utf-8").read().split("\n"); num = (np.round((np.asarray(Image.open(T + nom + "_finition.png").convert("RGB"))[..., 0].astype(np.float32) - .5) / 2) - 1).astype(np.int16)
p = np.load(T + nom + "_position.npy", mmap_mode="r")[::-1]; m = num == ORDRE.index("alu_poli_ext"); I, J = np.nonzero(m); q = np.asarray(p[I, J], np.float32); P = np.stack([q[:, 0], q[:, 2], -q[:, 1]], 1)
if np.abs(P).max() < 30: P = P / .0254
k = (P[:, 0] > 15) & (P[:, 1] > -5) & (P[:, 1] < 20) & (P[:, 2] < -190) & (P[:, 2] > -245); print("pixels", k.sum(), "boite", P[k].min(0).round(1), P[k].max(0).round(1)); I, J, P = I[k], J[k], P[k]
ao = np.asarray(Image.open(T + nom + "_ao.png").convert("L"))[I, J].astype(np.float32) / 255; c = np.asarray(Image.open(T + nom + "_couleur.png").convert("RGB"))[I, J].astype(np.float32) / 255; c = np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4); o = np.asarray(Image.open(T + nom + "_orm.png").convert("RGB"))[I, J].astype(np.float32) / 255
for lab, src in (("avant", R + "corr2/portes/avant/src_fuselage_ref"), ("apres", R + "corr2/portes/src/fuselage")):
    for x in ("patine", "patine_fus"): sys.modules.pop(x, None)
    sys.path.insert(0, src); PF = importlib.import_module("patine_fus"); PA = sys.modules["patine"]; sys.path.pop(0)
    F = object.__new__(PA.Feuille); F.c = c[None].copy(); F.orm = o[None].copy(); F.ao = ao[None]; F.P = P[None]; F.N = np.zeros_like(P)[None]; F.num = np.full((1, len(I)), ORDRE.index("alu_poli_ext"), np.int16); F.ordre = ORDRE; F.vide = np.zeros((1, len(I)), bool); F.px = .012; F.n = 1
    PA_ray = PF.rayures; PF.rayures = lambda *a, **k: None; PF._metaux(F); PF.rayures = PA_ray; L = F.c[0] @ [.2126, .7152, .0722]; g = ao > .15
    d = np.linalg.norm(P - np.median(P, 0), axis=1) < 4
    print(lab, "luminance 5/50/95 %%: %.3f %.3f %.3f" % tuple(np.percentile(L, [5, 50, 95])), "rapport sombre/clair %.2f" % (np.percentile(L, 5) / np.percentile(L, 95)), "rugosite 5/50/95 : %.3f %.3f %.3f" % tuple(np.percentile(F.orm[0, :, 1], [5, 50, 95])), "rouge/bleu des pixels sombres %.3f" % (F.c[0][L < np.percentile(L, 10)].mean(0)[0] / F.c[0][L < np.percentile(L, 10)].mean(0)[2]))
