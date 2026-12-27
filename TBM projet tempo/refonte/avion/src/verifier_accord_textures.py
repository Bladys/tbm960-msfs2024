# Les textures vont-elles avec les modeles ? Une texture cuite pour une autre version du modele a la bonne taille et le bon nom,
# mais ses ilots ne sont plus sous les bonnes faces : les couleurs se melangent.
#   python -X utf8 verifier_accord_textures.py <projet> [<autre projet> ...]        (un projet contient model\ et texture\)
# Mesure, materiau par materiau, au niveau 0 : part des triangles dont les sommets et le centre n'ont pas la meme couleur, comparee
# a la meme mesure quand la texture est decalee au hasard. Une texture juste donne une petite fraction, une texture fausse presque 1.
import json, os, sys
import numpy as np
from PIL import Image

Image.MAX_IMAGE_PIXELS = None
CT = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
NC = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}
MODELES = ("HELICE", "CAPOT", "MOTEUR", "TRAIN", "FUSELAGE", "EMPENNAGE", "PORTES", "CABINE", "AILE_GAUCHE", "AILE_DROITE", "TRAIN_GAUCHE", "TRAIN_DROIT", "GROUPE_PARC", "CALES_AVANT", "CALES_GAUCHE", "CALES_DROITE")
SEUIL = .45        # rapport au-dela duquel la texture est declaree fausse (justes : .00 a .39, fausses vues : .56 a .79)
ECRITS = ("TBM960_ETIQUETTES", "TBM960_AILE_ETIQUETTES", "TBM960_GPU_ETIQUETTES", "TBM960_CALES_ETIQUETTES")        # planche de textes : chaque face est a cheval sur deux couleurs, la mesure ne dit rien
FILS = ("TBM960_COUTURES",)        # points de couture : fil et trou alternent sur chaque face, meme cas que les textes
GEN = np.random.default_rng(5)


def lire(g, b, i):
    a = g["accessors"][i]; n = NC[a["type"]]; t = CT[a["componentType"]]; bv = g["bufferViews"][a["bufferView"]]
    o = bv.get("byteOffset", 0) + a.get("byteOffset", 0); pas = bv.get("byteStride") or n * np.dtype(t).itemsize; k = n * np.dtype(t).itemsize
    r = np.frombuffer(b, np.uint8, count=pas * (a["count"] - 1) + k, offset=o)
    v = np.lib.stride_tricks.as_strided(r, (a["count"], k), (pas, 1)).copy().view(t).reshape(a["count"], n)
    if t == np.uint16 and n == 2 and not a.get("normalized"): return np.frombuffer(v.tobytes(), np.float16).reshape(a["count"], 2).astype(np.float32)
    return v.astype(np.float32) / np.iinfo(t).max if a.get("normalized") else v


def ecart(im, uv, tri, dx=0., dy=0., saut=45):
    h, w = im.shape[:2]; p = uv[tri]; q = np.concatenate([p, p.mean(1, keepdims=True)], 1)
    # sommets rentres de 25 % vers le centre : on lit dans la face, pas sur le bord de l'ilot
    q[:, :3] = q[:, :3] * .75 + q[:, 3:4] * .25
    x = ((q[..., 0] + dx) % 1 * w).astype(int) % w; y = ((q[..., 1] + dy) % 1 * h).astype(int) % h; c = im[y, x].astype(np.int16)
    return np.abs(c[:, :3] - c[:, 3:4]).max(-1).max(-1) > saut


def raccord(im, L, dx=0., dy=0., saut=45):
    """grandes faces traversees par une bande peinte (fuselage) : la couleur doit etre la meme des deux cotes d'une coupe d'ilot. Sommets au meme endroit de l'avion, a deux endroits de l'image ; rend (coupes en desaccord, coupes). Lu a 3 % vers le centre de la face"""
    h, w = im.shape[:2]; X = np.concatenate([x[t].reshape(-1, 3) for u, t, x in L]); U = np.concatenate([(u[t] * .97 + u[t].mean(1, keepdims=True) * .03).reshape(-1, 2) for u, t, x in L]); N = np.concatenate([np.repeat(np.cross(x[t[:, 1]] - x[t[:, 0]], x[t[:, 2]] - x[t[:, 0]]), 3, 0) for u, t, x in L]); N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-20
    k = np.round(X / 1e-5).astype(np.int64); o = np.lexsort(k.T); a, b = o[:-1], o[1:]; z = (k[a] == k[b]).all(1) & (np.abs(U[a] - U[b]).max(1) > .02) & ((N[a] * N[b]).sum(1) > .97); a, b = a[z], b[z]
    c = lambda q: im[((U[q, 1] + dy) % 1 * h).astype(int) % h, ((U[q, 0] + dx) % 1 * w).astype(int) % w].astype(np.int16)
    return int((np.abs(c(a) - c(b)).max(1) > saut).sum()), len(a)


def projet(P):
    faux = []; print("\n" + P)
    for m in MODELES:
        f = os.path.join(P, "model", f"TBM960_{m}_LOD0.gltf")
        if not os.path.exists(f): print("  absent :", m); continue
        g = json.load(open(f, encoding="utf-8")); b = open(os.path.join(P, "model", g["buffers"][0]["uri"]), "rb").read(); par = {}; pos = {}
        for me in g["meshes"]:
            for pr in me["primitives"]:
                if "TEXCOORD_0" not in pr["attributes"] or "material" not in pr: continue
                par.setdefault(pr["material"], []).append((lire(g, b, pr["attributes"]["TEXCOORD_0"]), lire(g, b, pr["indices"]).reshape(-1, 3).astype(np.int64))); pos.setdefault(pr["material"], []).append(lire(g, b, pr["attributes"]["POSITION"]).astype(float))
        for k, L in sorted(par.items()):
            ma = g["materials"][k]; t = ma.get("pbrMetallicRoughness", {}).get("baseColorTexture")
            if t is None or ma["name"] in ECRITS + FILS: continue
            tx = g["textures"][t["index"]]; s = tx.get("source")
            if s is None: s = next(iter(tx["extensions"].values()))["source"]
            u = os.path.basename(g["images"][s]["uri"].replace("\\", "/")); im = os.path.join(P, "texture", u)
            if not os.path.exists(im): print("  image absente :", u); faux.append(u); continue
            A = np.asarray(Image.open(im).convert("RGB")); aire = A.shape[0] * A.shape[1]; v = d = n = 0
            for uv, tri in L:
                e = uv[tri]; s2 = np.abs((e[:, 1, 0] - e[:, 0, 0]) * (e[:, 2, 1] - e[:, 0, 1]) - (e[:, 2, 0] - e[:, 0, 0]) * (e[:, 1, 1] - e[:, 0, 1])) / 2 * aire
                tri = tri[(s2 > 6) & (s2 < 30000)]
                if len(tri) == 0: continue
                v += ecart(A, uv, tri).sum(); n += len(tri); d += np.mean([ecart(A, uv, tri, *GEN.uniform(.15, .85, 2)).sum() for _ in range(6)])
            if n < 60 or d / n < .02: print(f"  {m:9s} {ma['name']:26s} trop uni pour juger ({n} faces)"); continue
            r = v / d
            if r >= SEUIL:      # peinture presque unie ou caoutchouc moucheté : on ne garde que les grands ecarts de couleur, qu'une image juste ne montre presque jamais
                T = [(uv, tri) for uv, tri in L]; v2 = sum(ecart(A, uv, tri, saut=90).sum() for uv, tri in T); d2 = sum(np.mean([ecart(A, uv, tri, *GEN.uniform(.15, .85, 2), saut=90).sum() for _ in range(6)]) for uv, tri in T); r = min(r, v2 / max(d2, 1))
            if r >= SEUIL and "FUSELAGE" in ma["name"]:
                Q = [(u_, t_, x_) for (u_, t_), x_ in zip(L, pos[k])]; f1, nb = raccord(A, Q); f0 = np.mean([raccord(A, Q, *GEN.uniform(.15, .85, 2))[0] for _ in range(6)]); print(f"            coupes d'ilots de {ma['name']} : {f1} en desaccord sur {nb}, texture decalee {f0:.0f}")
                if nb >= 20 and f0 > max(8, .1 * nb): r = f1 / f0      # 28 coupes toutes justes par hasard : moins d une chance sur dix millions
            etat = "ok" if r < SEUIL else "FAUX"; faux += [ma["name"]] * (etat == "FAUX")
            print(f"  {m:9s} {ma['name']:26s} {n:7d} faces  {v / n:6.1%} a cheval sur deux couleurs, {d / n:6.1%} texture decalee, rapport {r:4.2f}  {etat}")
    print("  RESULTAT :", "TEXTURES ET MODELES NE VONT PAS ENSEMBLE : " + ", ".join(faux) if faux else "les textures vont avec les modeles"); return not faux


if __name__ == "__main__": sys.exit(0 if all([projet(p) for p in sys.argv[1:]]) else 1)
