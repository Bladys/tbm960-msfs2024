# -*- coding: utf-8 -*-
"""Pourquoi les lettres du pneu avant deviennent noires aux niveaux 1 et 2 : que porte la planche sous les lettres en relief ?"""
import sys, os, numpy as np
T = "H:/TBM 980/TBM 960/TBM projet tempo/"; sys.path.insert(0, T + "avion/src"); from gltf_np import Modele; from PIL import Image
Image.MAX_IMAGE_PIXELS = None; P = T + "cockpit_d/integration/projet/"
def flanc(n):
    d = Modele(P + "model/TBM960_TRAIN_LOD%d.gltf" % n); V, U, M = [], [], []
    for i, no in enumerate(d.N):
        if no.get("name") != "ROUE_DETAIL" or "mesh" not in no: continue
        for p in d.j["meshes"][no["mesh"]]["primitives"]:
            A = p["attributes"]; I = np.asarray(d.lit(p["indices"])).astype(int).reshape(-1, 3); X = np.asarray(d.lit(A["POSITION"])).astype(float); u = np.asarray(d.lit(A["TEXCOORD_0"])).astype(float); m = d.j["materials"][p["material"]]["name"]; V.append(X[I]); U.append(u[I]); M += [m] * len(I)
    return np.concatenate(V), np.concatenate(U), np.array(M)
for n in (0, 1, 2):
    V, U, M = flanc(n); print("niveau", n, "matieres", {m: int((M == m).sum()) for m in np.unique(M)}, "| UV min/max", np.round(U.min((0, 1)), 3), np.round(U.max((0, 1)), 3))
a = Image.open(P + "texture/TBM960_ROUE_ALBD.png").convert("RGB"); c = Image.open(P + "texture/TBM960_ROUE_COMP.png").convert("RGB"); print(a.size, c.size)
a.resize((1024, 1024), Image.LANCZOS).save("travail/roue_albd.png"); Image.fromarray(np.asarray(c)[..., 0]).resize((1024, 1024), Image.LANCZOS).save("travail/roue_ao.png")
