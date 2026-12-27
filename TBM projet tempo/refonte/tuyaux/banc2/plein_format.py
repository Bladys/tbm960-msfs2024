# -*- coding: utf-8 -*-
"""Dernier niveau de detail a la taille du modele complet.
Le jeu mesure la taille d'un module sur la sphere de son DERNIER niveau, pas sur celle du niveau qu'il affiche. Vu dans le jeu le 24/12/2026 (Debug LODs) : le poste de pilotage, dont le dernier niveau
etait une molette de 7 cm, etait mesure a 15 % depuis l'oeil du pilote au lieu de plus de 100 %, donc montre simplifie et sans zones de clic.
Ici, quand la boite du dernier niveau fait moins de 90 % de celle du niveau 0, deux triangles de 0,5 mm sont ajoutes aux deux coins opposes de la boite du niveau 0, dans une piece fixe du modele.
Les quatre modules du fuselage (decoupe.py) se completent des 99 %, et sur une seule boite, celle du fuselage entier, portes fermees : ils sont les morceaux d'un meme objet, une porte ouverte sort de la boite de son propre
module, et leurs seuils sont au plancher du jeu, ou chaque pour cent de taille vaut autant de distance d'affichage (decoupe.MESURE_COMMUNE = False : chacun sur la sienne).
Sans effet si c'est deja fait.   python plein_format.py <dossier des modeles>"""
import glob, json, os, re, sys
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gltf_np import Modele
import decoupe

PORTEUR = {"TBM960_POSTE": ("POSTE_FIXES", "TBM960_POSTE")}      # piece fixe a creer (nom, parent) quand le dernier niveau n'a que des pieces mobiles
SEUIL, SEUIL_FUSELAGE, COTE = .90, .99, .0005


def boite(m):
    W = m.mondes(); P = []
    for i, n in enumerate(m.N):
        if "mesh" not in n: continue
        for p in m.j["meshes"][n["mesh"]]["primitives"]:
            a = m.j["accessors"][p["attributes"]["POSITION"]]; lo, hi = np.array(a["min"], float), np.array(a["max"], float); C = np.array([[(lo, hi)[k >> d & 1][d] for d in range(3)] + [1] for k in range(8)]); P.append((W[i] @ C.T).T[:, :3])
    P = np.concatenate(P); return P.min(0), P.max(0)


def complete(f, lo, hi, module):
    m = Modele(f); j = m.j; b = bytearray(m.b); W = m.mondes(); nom, parent = PORTEUR.get(module, (None, None)); ix = {n["name"]: i for i, n in enumerate(m.N)}
    if nom and nom not in ix:
        k = len(m.N); j["meshes"].append({"name": nom, "primitives": []}); m.N.append({"name": nom, "mesh": len(j["meshes"]) - 1, "extensions": {"ASOBO_unique_id": {"id": nom}}}); m.N[ix[parent]].setdefault("children", []).append(k); i = k; M = W[ix[parent]]
    else:
        if nom: i = ix[nom]
        else: i = max((i for i, n in enumerate(m.N) if "mesh" in n and "skin" not in n), key=lambda i: sum(j["accessors"][p["indices"]]["count"] for p in j["meshes"][m.N[i]["mesh"]]["primitives"]))      # la plus grosse piece
        M = W[i]
    modele = next(p for n in m.N if "mesh" in n for p in j["meshes"][n["mesh"]]["primitives"]); uv = m.lit(modele["attributes"]["TEXCOORD_0"])[0].astype(np.float32)
    if j["meshes"][m.N[i]["mesh"]]["primitives"]: modele = j["meshes"][m.N[i]["mesh"]]["primitives"][0]; uv = m.lit(modele["attributes"]["TEXCOORD_0"])[0].astype(np.float32)
    d = np.eye(3) * COTE; V = np.array([lo, lo + d[0], lo + d[1], hi, hi - d[0], hi - d[1]]); inv = np.linalg.inv(M); V = (inv @ np.c_[V, np.ones(6)].T).T[:, :3].astype(np.float32); T = np.array([[0, 1, 2], [3, 4, 5]], np.uint16)
    n = np.cross(V[1] - V[0], V[2] - V[0]); n = n / np.linalg.norm(n); N = np.tile(n, (6, 1)).astype(np.float32)

    def ajoute(x, cible, genre, bornes=False):
        while len(b) % 4: b.append(0)
        j["bufferViews"].append({"buffer": 0, "byteLength": x.nbytes, "byteOffset": len(b), "target": cible}); a = {"bufferView": len(j["bufferViews"]) - 1, "componentType": 5126 if x.dtype == np.float32 else 5123, "count": x.size if genre == "SCALAR" else len(x), "type": genre}
        if bornes: a["min"], a["max"] = x.min(0).astype(float).tolist(), x.max(0).astype(float).tolist()
        b.extend(x.tobytes()); j["accessors"].append(a); return len(j["accessors"]) - 1
    j["meshes"][m.N[i]["mesh"]]["primitives"].append({"attributes": {"POSITION": ajoute(V, 34962, "VEC3", True), "NORMAL": ajoute(N, 34962, "VEC3"), "TEXCOORD_0": ajoute(np.tile(uv, (6, 1)), 34962, "VEC2")}, "indices": ajoute(T.reshape(-1), 34963, "SCALAR"), "material": modele["material"]})
    while len(b) % 4: b.append(0)
    j["buffers"][0]["byteLength"] = len(b); q = os.path.join(os.path.dirname(f), j["buffers"][0]["uri"])
    for g, x in ((q, bytes(b)), (f, json.dumps(j, ensure_ascii=False, separators=(",", ":")).encode("utf-8"))): open(g + ".neuf", "wb").write(x); os.replace(g + ".neuf", g)
    return m.N[i]["name"]


def fuselage_entier(dossier):
    """boite commune des modules du fuselage, au niveau 0"""
    B = [boite(Modele(f)) for f in [os.path.join(dossier, m + "_LOD0.gltf") for m in decoupe.MODELES] if os.path.exists(f)]; return np.min([b[0] for b in B], 0), np.max([b[1] for b in B], 0)


def tout(dossier):
    R = []; E = fuselage_entier(dossier) if decoupe.MESURE_COMMUNE else None
    for f0 in sorted(glob.glob(os.path.join(dossier, "TBM960_*_LOD0.gltf"))):
        module = os.path.basename(f0)[:-10]; L = sorted(glob.glob(os.path.join(dossier, module + "_LOD[1-9].gltf")))
        if not L: continue
        a, z = E if E and module in decoupe.MODELES else boite(Modele(f0)); r = lambda f: (lambda c, d: np.linalg.norm(d - c) / np.linalg.norm(z - a))(*boite(Modele(f))); avant = r(L[-1])
        if avant >= (SEUIL_FUSELAGE if module in decoupe.MODELES else SEUIL): continue
        n = complete(L[-1], a, z, module); R.append("dernier niveau a la taille du %s : %s, %.0f %% -> %.0f %% (piece %s), rayon %.2f m" % ("fuselage entier" if E and module in decoupe.MODELES else "modele", os.path.basename(L[-1]), 100 * avant, 100 * r(L[-1]), n, np.linalg.norm(z - a) / 2))
    return R


if __name__ == "__main__":
    for l in tout(sys.argv[1]): print(l)
