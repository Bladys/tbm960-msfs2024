# -*- coding: utf-8 -*-
"""Boite au repos des pieces deformables, elargie a la place qu'elles prennent vraiment.
Pour savoir si une piece est dans le champ, le jeu prend la boite de ses sommets AU REPOS, meme pour une piece a os. Vu dans le jeu le 24/12/2026, a pied : le cable du groupe de parc, couche au sol au repos,
s'effacait tout entier des que le sol sortait par le bas de l'image, a moins de 4 m, alors que le cable branche etait en plein milieu.
Ici, quand une piece deformable sort de plus de 8 cm de sa boite au repos pendant une animation, deux triangles de 0,5 mm sont ajoutes dans sa premiere primitive, aux coins opposes de la place totale (repere du noeud).
Ils tiennent a l'os qui bouge le moins et ne comptent pas dans la place de la piece (reperes()) : un second passage est sans effet.   python champ_peaux.py <dossier des modeles> [voir]"""
import glob, itertools, json, os, sys
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gltf_np import Modele

SEUIL, COTE, MARGE = .08, .0005, .02
ENSEMBLE = {"TBM960_GROUPE_PARC": ("GPU_CABLE", "GPU_SOL_")}      # animations a jouer aussi ensemble : le cable branche, chariot regle a toutes les hauteurs


def duree(m, a): return max(m.j["accessors"][s["input"]]["max"][0] for s in a["samplers"])


def instants(m, module):
    """Toutes les poses a essayer : repos, chaque animation seule, et les reunions de ENSEMBLE."""
    A = {a["name"]: duree(m, a) for a in m.j.get("animations", [])}; T = [None] + [{k: float(t)} for k, d in A.items() for t in np.linspace(0, d, 9)]
    if module in ENSEMBLE:
        chef, avec = ENSEMBLE[module]; S = [k for k in A if k.startswith(avec)]
        if chef in A:
            for c in np.linspace(0, A[chef], 9): T += [dict([(chef, float(c))] + [(k, float(A[k] * h)) for k, h in zip(S, H)]) for H in itertools.product((0, 1), repeat=len(S))]
    return T


def reperes(X, I):
    """Nombre de sommets ajoutes ici a la fin d'une primitive : groupes de six, deux triangles de COTE m de cote."""
    n = 0; I = I.reshape(-1); d = lambda a, b, v: np.abs(b - a - v).max() < 5e-6; x, y = np.array([COTE, 0, 0]), np.array([0, COTE, 0])
    while len(X) - n >= 12 and len(I) - n >= 9:
        k = len(X) - n; v = X[k - 6:k].astype(float)
        if not np.array_equal(I[len(I) - n - 6:len(I) - n], np.arange(k - 6, k)) or not (d(v[0], v[1], x) and d(v[0], v[2], y) and d(v[4], v[3], x) and d(v[5], v[3], y)): break
        n += 6
    return n


def places(m, poses):
    """Pour chaque piece a peau : boite au repos et boite de toutes les poses, dans le repere du noeud ; os le plus calme."""
    P = [i for i, n in enumerate(m.N) if "skin" in n]; W0 = m.mondes(); R = {}
    for i in P:
        s = m.j["skins"][m.N[i]["skin"]]; prims = m.j["meshes"][m.N[i]["mesh"]]["primitives"]; acc = [m.j["accessors"][p["attributes"]["POSITION"]] for p in prims]
        R[i] = dict(repos=(np.min([a["min"] for a in acc], 0), np.max([a["max"] for a in acc], 0)), lo=np.full(3, 1e9), hi=np.full(3, -1e9), B=m.lit(s["inverseBindMatrices"]).reshape(-1, 4, 4).transpose(0, 2, 1).astype(float), os=s["joints"], vont=np.zeros(len(s["joints"])), inv=np.linalg.inv(W0[i]),
                    prims=[(np.c_[X, np.ones(len(X))][:q].astype(float), J[:q], w[:q].astype(float)) for X, J, w, q in ((X, m.lit(p["attributes"]["JOINTS_0"]), m.lit(p["attributes"]["WEIGHTS_0"]), len(X) - reperes(X, m.lit(p["indices"]))) for p in prims for X in [m.lit(p["attributes"]["POSITION"])])])
    for t in poses:
        W = m.mondes(t)
        for i, r in R.items():
            K = np.stack([r["inv"] @ W[q] @ b for q, b in zip(r["os"], r["B"])]); r["vont"] = np.maximum(r["vont"], np.abs(K - np.eye(4)).max((1, 2)))
            for P, J, w in r["prims"]:
                X = np.einsum("vj,vjab,vb->va", w, K[J], P)[:, :3]; r["lo"], r["hi"] = np.minimum(r["lo"], X.min(0)), np.maximum(r["hi"], X.max(0))
    return R


def sort(r): return float(max((r["repos"][0] - r["lo"]).max(), (r["hi"] - r["repos"][1]).max()))


def elargit(f, module, ecrire=True):
    m = Modele(f); L = []
    if not any("skin" in n for n in m.N): return L
    j = m.j; b = bytearray(m.b); R = places(m, instants(m, module)); change = False
    for i, r in R.items():
        d = sort(r)
        if d <= SEUIL: continue
        L.append("%s, %s : sortait de %.2f m de sa boite au repos" % (os.path.basename(f), m.N[i]["name"], d))
        if not ecrire: continue
        lo, hi = np.minimum(r["lo"], r["repos"][0]) - MARGE, np.maximum(r["hi"], r["repos"][1]) + MARGE; e = np.eye(3) * COTE; os_calme = int(np.argmin(r["vont"]))
        p = j["meshes"][m.N[i]["mesh"]]["primitives"][0]; n0 = j["accessors"][p["attributes"]["POSITION"]]["count"]; n = np.cross(e[0], e[1]); n = n / np.linalg.norm(n)
        N = {"POSITION": np.array([lo, lo + e[0], lo + e[1], hi, hi - e[0], hi - e[1]]), "NORMAL": np.tile(n, (6, 1)), "JOINTS_0": np.tile([os_calme, 0, 0, 0], (6, 1)), "WEIGHTS_0": np.tile([1., 0, 0, 0], (6, 1)), "TANGENT": np.tile([1., 0, 0, 1], (6, 1))}

        def refait(ia, ajout, cible):
            """Meme accesseur, donnees rallongees dans une vue neuve."""
            a = j["accessors"][ia]; x = m.lit(ia); y = np.concatenate([x, np.asarray(ajout).astype(x.dtype).reshape((-1,) + x.shape[1:])]); a["count"] = len(y)
            while len(b) % 4: b.append(0)
            j["bufferViews"].append({"buffer": 0, "byteLength": y.nbytes, "byteOffset": len(b), "target": cible}); a["bufferView"] = len(j["bufferViews"]) - 1; a.pop("byteOffset", None); b.extend(y.tobytes())
            if "min" in a: a["min"], a["max"] = np.atleast_2d(y.T).T.min(0).astype(float).tolist(), np.atleast_2d(y.T).T.max(0).astype(float).tolist()
        partage = [q for h in j["meshes"] for q in h["primitives"] if q is not p and set(q["attributes"].values()) & set(p["attributes"].values())]; assert not partage, (f, m.N[i]["name"], "sommets partages avec une autre primitive")
        for k, ia in p["attributes"].items():
            if k not in N: x = m.lit(ia); N[k] = np.repeat(x[:1], 6, 0)
            refait(ia, N[k], 34962)
        ii = p["indices"]; assert j["accessors"][ii]["componentType"] == 5125 or n0 + 6 < 65535, (f, "trop de sommets pour des indices courts")
        if [q for h in j["meshes"] for q in h["primitives"] if q is not p and q["indices"] == ii]:      # l'exportateur ecrit une seule fois la liste de triangles de deux pieces de meme maillage (les deux cables de porte de la refonte) : la piece elargie recoit la sienne
            j["accessors"].append(dict(j["accessors"][ii])); ii = p["indices"] = len(j["accessors"]) - 1
        refait(ii, np.arange(n0, n0 + 6), 34963); change = True
    if change:
        while len(b) % 4: b.append(0)
        j["buffers"][0]["byteLength"] = len(b); q = os.path.join(os.path.dirname(f), j["buffers"][0]["uri"])
        for g, x in ((q, bytes(b)), (f, json.dumps(j, ensure_ascii=False, separators=(",", ":")).encode("utf-8"))): open(g + ".neuf", "wb").write(x); os.replace(g + ".neuf", g)
    return L


def tout(dossier, ecrire=True):
    R = []
    for f in sorted(glob.glob(os.path.join(dossier, "TBM960_*_LOD[0-9].gltf"))): R += elargit(f, os.path.basename(f)[:-10], ecrire)
    return R


if __name__ == "__main__":
    for l in tout(sys.argv[1], "voir" not in sys.argv[2:]): print(l)
