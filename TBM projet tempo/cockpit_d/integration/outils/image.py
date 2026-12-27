# -*- coding: utf-8 -*-
"""Images du poste sans carte graphique ni jeu, sur la copie integration/projet (lancer de rayons de poste/outils, fichiers temporaires et images chez nous).
python image.py <sortie.jpg> vue=<numero de camera ou oeil ou x,y,a:x,y,a> [sans=NOEUD,...] [modules=...] [champ=.45] [taille=1280x720] [niveau=0] [gain=1]"""
import json, os, sys
import numpy as np
ICI = os.path.dirname(os.path.abspath(__file__)).replace("\\", "/"); I = os.path.dirname(ICI); T = os.path.abspath(I + "/../..").replace("\\", "/"); sys.dont_write_bytecode = True; sys.path[:0] = [T + "/poste/outils", ICI]
import scene as S
S.TRAVAIL = I + "/travail/rayons"; os.makedirs(S.TRAVAIL, exist_ok=True)
import photo as F, vue as V, vues
F.TEX = I + "/projet/texture"; V.IMG = I + "/images"; MOD = I + "/projet/model"
EM = {"TBM960_ECRAN_G": "TBM960_ECRAN_G.png", "TBM960_ECRAN_C": "TBM960_ECRAN_C.png", "TBM960_ECRAN_D": "TBM960_ECRAN_D.png", "TBM960_ECRAN_TAC_G": "TBM960_ECRAN_TAC_G.png", "TBM960_ECRAN_TAC_D": "TBM960_ECRAN_TAC_D.png"}; _P = {}; ANC = V.eclaire


def page(m):
    if m not in _P:
        from PIL import Image
        f = T + "/cockpit_d/g3000/captures/" + EM[m]; _P[m] = (np.asarray(Image.open(f).convert("RGB")).astype(float) / 255) ** 2.2 if os.path.exists(f) else np.full((8, 8, 3), .05)
    return _P[m]


def eclaire(D, X, K, poste=True):
    """les pages capturees par le groupe G3000 sur les vitres, comme dans le jeu"""
    a, al = ANC(D, X, K, poste); M = np.concatenate(D.M); UV = np.vstack(D.UV).reshape(-1, 3, 2); t = X[..., 0].astype(np.int64)
    for k, m in enumerate(D.mj):
        if m["name"] not in EM: continue
        q = (t >= 0) & (M[np.maximum(t, 0)] == k)
        if not q.any(): continue
        u, v = X[..., 1][q], X[..., 2][q]; w = np.c_[1 - u - v, u, v]; b = np.einsum("pk,pkc->pc", w, UV[t[q]]); P = page(m["name"]); h, l = P.shape[:2]; a[q] = 1.2 * P[np.clip((b[:, 1] * h).astype(int), 0, h - 1), np.clip((b[:, 0] * l).astype(int), 0, l - 1)]
    return a, al


V.eclaire = eclaire


def decor(modules=("FUSELAGE", "COCKPIT", "TABLETTE"), niveau=0, sans=(), temps=None):
    D = V.Poste()
    for m in modules:
        f = "TBM960_" + m; k = niveau
        while not os.path.exists("%s/%s_LOD%d.gltf" % (MOD, f, k)): k -= 1
        D.ajoute(f, k, (temps or {}).get(m), sans=tuple(sans) + ("COCKPIT_OCCULTEUR", "PANEL_COLLISION", "WINDSHIELD_COLLISION"), dossier=MOD)
    D.lueur = {m["name"]: 0. for m in D.mj}; return D


def tire(D, vue, sortie, champ=None, L=1280, H=720, gain=1.):
    if vue == "oeil": o, v, g = vues.OEIL, V.direction(vues.OEIL, 5, -14), .62
    elif ":" in vue: o, v = (np.array([float(x) for x in q.split(",")]) for q in vue.split(":")); g = .45
    else: o, v = next((np.array(x[4], float), np.array(x[5], float)) for x in vues.VUES if str(x[0]) == vue); g = vues.champ()
    V.rend(D, o, v, champ or g, L, H, "im", fichier=sortie, gain=gain); print(sortie, flush=True)


if __name__ == "__main__":
    A = [a for a in sys.argv[1:] if "=" not in a]; O = dict(a.split("=", 1) for a in sys.argv[1:] if "=" in a); D = decor(tuple(O.get("modules", "FUSELAGE,COCKPIT,TABLETTE").split(",")), int(O.get("niveau", 0)), tuple(x for x in O.get("sans", "").split(",") if x)); L, H = map(int, O.get("taille", "1280x720").split("x"))
    for f, v in zip(A, O["vue"].split(";")): tire(D, v, f, float(O["champ"]) if "champ" in O else None, L, H, float(O.get("gain", 1)))
