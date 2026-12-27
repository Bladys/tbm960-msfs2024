# -*- coding: utf-8 -*-
"""À lancer après chaque export (étape « exporte » de chaine.sh), sur les fichiers de <dossier model>. Sans effet si c'est déjà fait.
  1. câble : le repos de chaque os est sa position de liaison (os_au_repos.py ; l'exporteur le fait déjà, simple garantie) ;
  2. sol en pente : quatre nœuds au-dessus du chariot, SOL_HAUTEUR > SOL_ROULIS > SOL_TANGAGE > SOL_RETOUR, commandés par GPU_SOL_HAUTEUR (±5,25 pouces), GPU_SOL_ROULIS (±6°, + = côté gauche levé) et GPU_SOL_TANGAGE (±5°, + = avant levé) autour du milieu de l'empattement, au sol ;
     fiche branchée : trois nœuds au-dessus de la fiche et de chaque os, GPU_SOL_CABLE_TANGAGE, _ROULIS et _HAUTEUR, défont ce mouvement en proportion de C.POIDS_SOL (0 au trou de la tôle, 1 à la fiche) : la fiche reste dans la prise de l'avion ;
  3. boîtes de clic : portées par le chariot, elles le suivent quand il est réglé en pente ;
  4. comportements réécrits avec les nœuds et les animations du modèle fini.
    FAMILLE=gb23 python apres_export.py <dossier model>"""
import sys, os, glob, json
ICI = os.path.dirname(os.path.abspath(__file__)); COMMUN = os.path.join(ICI, "..", "..", "commun"); sys.path[:0] = [ICI, COMMUN]
import chemin
import numpy as np
import mouv_gb23_cable as C, comportements_gb23 as CG, comportements
from verifier_export import G
import os_au_repos

IN = .0254; DUREE = 10 / 3; M = "TBM960_GROUPE_PARC"; CS = CG.COURSE_SOL; CENTRE = np.asarray(CG.CENTRE_SOL, float); SOLS = ("GPU_SOL_HAUTEUR", "GPU_SOL_ROULIS", "GPU_SOL_TANGAGE", "GPU_SOL_CABLE_HAUTEUR", "GPU_SOL_CABLE_ROULIS", "GPU_SOL_CABLE_TANGAGE")
X_, Z_ = (0, 1.0), (2, 1.0)


def tour(axe, deg):
    """trois rotations (x, y, z, w) : -deg, 0, +deg autour de l'axe (rang, sens)"""
    g = np.radians(np.array([-deg, 0, deg])) / 2; q = np.zeros((3, 4)); q[:, axe[0]] = axe[1] * np.sin(g); q[:, 3] = np.cos(g); return q


def pente(f):
    g = G(f); j = g.j; N = j["nodes"]
    if "SOL_HAUTEUR" in g.id: return "sol en pente déjà en place"
    uri = os.path.join(os.path.dirname(f), j["buffers"][0]["uri"]); b = bytearray(open(uri, "rb").read()); A = {}

    def range_(x, genre, bornes=False):
        while len(b) % 4: b.append(0)
        x = np.asarray(x, np.float32); j["bufferViews"].append(dict(buffer=0, byteOffset=len(b), byteLength=x.nbytes)); a = dict(bufferView=len(j["bufferViews"]) - 1, componentType=5126, count=x.size if genre == "SCALAR" else len(x), type=genre)
        if bornes: a.update(min=[float(x.min())], max=[float(x.max())])
        b.extend(x.tobytes()); j["accessors"].append(a); return len(j["accessors"]) - 1
    t = range_(np.array([0, DUREE / 2, DUREE]), "SCALAR", True)

    def noeud(nom, enfants, T=None, R=None):
        n = dict(name=nom, children=list(enfants), extensions={"ASOBO_unique_id": {"id": nom}}); n.update(translation=[float(v) for v in (T if T is not None else (0, 0, 0))], rotation=[float(v) for v in (R if R is not None else (0, 0, 0, 1))]); N.append(n); return len(N) - 1

    def cle(anim, i, chemin, x): a = A.setdefault(anim, dict(name=anim, channels=[], samplers=[])); a["samplers"].append(dict(input=t, interpolation="LINEAR", output=range_(x, "VEC3" if chemin == "translation" else "VEC4"))); a["channels"].append(dict(sampler=len(a["samplers"]) - 1, target=dict(node=i, path=chemin)))
    pere = {c: i for i, n in enumerate(N) for c in n.get("children", [])}; ch = g.id["CHARIOT"]; assert np.allclose(N[ch].get("translation", (0, 0, 0)), 0, atol=1e-6) and np.allclose(N[ch].get("rotation", (0, 0, 0, 1)), (0, 0, 0, 1), atol=1e-6), "le chariot n'est pas à sa place au repos"
    # boîtes de clic : du nœud de placement au chariot, qui est à la même place au repos
    B = [i for i, n in enumerate(N) if n["name"].startswith("CLIC_")]
    for i in B: assert pere[i] == pere[ch], n["name"]
    N[pere[ch]]["children"] = [c for c in N[pere[ch]]["children"] if c not in B]; N[ch]["children"] += B
    # chariot : H . centre . roulis . tangage . retour
    r = noeud("SOL_RETOUR", [ch], -CENTRE * IN); q = noeud("SOL_TANGAGE", [r]); o = noeud("SOL_ROULIS", [q], CENTRE * IN); h = noeud("SOL_HAUTEUR", [o]); N[pere[ch]]["children"] = [h if c == ch else c for c in N[pere[ch]]["children"]]
    cle("GPU_SOL_HAUTEUR", h, "translation", np.outer([-1, 0, 1], [0, CS["HAUTEUR"] * IN, 0])); cle("GPU_SOL_ROULIS", o, "rotation", tour(Z_, CS["ROULIS"])); cle("GPU_SOL_TANGAGE", q, "rotation", tour(X_, -CS["TANGAGE"]))
    # fiche et os : mouvement inverse, en proportion ; le pivot de chaque os est décalé pour que son déplacement soit la part voulue de celui de la prise (calcul de l'équilibre : travail/gb23/cable/pente.py)
    L = C.poses(1.0)[:, :3, 3]; W = [("FICHE", 1.0, CENTRE)] + [("CABLE_%02d" % k, float(w), CENTRE + L[k] - L[-1]) for k, w in enumerate(C.POIDS_SOL)]; n_ = 0
    for nom, w, piv in W:
        i = g.id.get(nom)
        if i is None or w <= 0: continue
        p = pere[i]; c = noeud(nom + "_SOL_H", [i], -piv * IN); r = noeud(nom + "_SOL_R", [c]); q = noeud(nom + "_SOL_T", [r], piv * IN); N[p]["children"] = [q if k == i else k for k in N[p]["children"]]; n_ += 1
        cle("GPU_SOL_CABLE_TANGAGE", q, "rotation", tour(X_, w * CS["TANGAGE"])); cle("GPU_SOL_CABLE_ROULIS", r, "rotation", tour(Z_, -w * CS["ROULIS"])); cle("GPU_SOL_CABLE_HAUTEUR", c, "translation", -piv * IN + np.outer([1, 0, -1], [0, w * CS["HAUTEUR"] * IN, 0]))
    j.setdefault("animations", []).extend(A[k] for k in SOLS if k in A); j["buffers"][0]["byteLength"] = len(b); open(uri, "wb").write(bytes(b)); json.dump(j, open(f, "w", encoding="utf-8"), indent=1)
    return "sol en pente : %d nœuds, fiche et os suivis : %d ; %d boîtes de clic portées par le chariot" % (4 + 3 * n_, n_, len(B))


if __name__ == "__main__":
    D = sys.argv[1]
    for f in sorted(glob.glob(os.path.join(D, M + "_LOD*.gltf"))): print("%-30s %s ; os remis à leur liaison : %d sur %d" % (os.path.basename(f), pente(f), *os_au_repos.pose(f)))
    j = json.load(open(os.path.join(D, M + "_LOD0.gltf"), encoding="utf-8")); comportements.MODELES[M] = CG.texte(M, {n["name"] for n in j["nodes"]}, {a["name"] for a in j["animations"]}); comportements.inscrit(D, (M,))
