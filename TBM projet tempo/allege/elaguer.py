# -*- coding: utf-8 -*-
"""Retire du moteur et de l'helice les triangles que personne ne voit de l'exterieur, et reecrit les modeles glTF. Rien d'autre ne change : places, UV, normales, noeuds, animations, matieres.
python elaguer.py <module> <niveau> choisit [expo=.05] [rend=.05]        lit travail/px_*, ecrit travail/retire_<module>_L<n>.npz
python elaguer.py <module> <niveau> ecrit <dossier de sortie>   reecrit <module>_LOD<n>.gltf et .bin
Un sommet garde ses valeurs au bit pres ; les sommets qui ne servent plus sont retires."""
import copy, glob, json, os, sys
import numpy as np
import scene as S
from coupe import Piece
from gltf_np import Modele, CT, NC

LOTS = lambda mod, nom: "H" if mod.endswith("HELICE") else "ABC" if nom in ("MOTEUR_OUVERTURES", "ARBRE_HELICE_MESH", "MOTEUR_ENSEMBLE") else "BC" if nom.startswith("MOTEUR_PUITS") else "A"


def pixels(mod, q):
    """Pixels par triangle, toutes series reunies ; et pour les series de controle, le poids des trous que laisserait un triangle retire (4 par pixel de fond, 1 par pixel de creux)."""
    out, trous, vu = {}, {}, {}
    for lot in "ABCH":
        F = sorted(glob.glob(os.path.join(S.TRAVAIL, "px_%s_L%d_%s_g*.npz" % (mod[7:], q, lot)))); X = {}
        for f in F:
            z = np.load(f)
            for k in z.files:
                if k.startswith("trou_"): trous[k[5:]] = trous.get(k[5:], 0) + z[k]
                else: X[k] = X.get(k, 0) + z[k]
        if X: out[lot] = X; vu[lot] = (len(F), sum(int(v.sum()) for v in X.values()))
    return out, trous, vu


def choisit(mod, q, expo=.05, rend=None, petit=6.0):
    """Retire les triangles sans aucun pixel, sauf une rangee autour de ce qui se voit, puis les petites pieces entieres (moins de `petit` pouces) vues a moins de `expo` : pixels par pouce carre, rapportes a ceux des surfaces bien visibles de la meme famille, et qui coutent cher : moins de `rend` fois les pixels par triangle de la moyenne.
    Une piece visible, meme petite, ou qui ne coute presque rien, n'est jamais retiree."""
    rend = rend if rend is not None else .02 if mod.endswith("HELICE") else .05
    m = Modele(os.path.join(S.MODELES, "%s_LOD%d.gltf" % (mod, q))); PX, TR, vu = pixels(mod, q); FAM = {}; print("   mesures :", {k: "%d series, %.1f M px" % (n, t / 1e6) for k, (n, t) in vu.items()})
    for i, n in enumerate(m.N):
        if "mesh" not in n: continue
        for k in range(len(m.j["meshes"][n["mesh"]]["primitives"])):
            c = "%d_%d" % (i, k); X = [PX[l][c] for l in LOTS(mod, n["name"]) if l in PX and c in PX[l]]
            if X: p = Piece(m, i, k, sum(X)); p.trou = TR.get(c, np.zeros(len(p.px), np.int64)); FAM.setdefault(LOTS(mod, n["name"]), []).append(p)
            else: print("   pas mesure, garde entier :", n["name"], k)
    T, RET = np.zeros(4), {}
    for fam, L in FAM.items():
        G = [p.choisit(1, 3, 4) for p in L]; s, f, ft = np.zeros(4), 0, 0; de = np.concatenate([p.px / np.maximum(p.aire, 1e-6) for p in L]); ai = np.concatenate([p.aire for p in L]); o = np.argsort(de); cu = np.cumsum(ai[o] * (de[o] > 0)); ref = np.interp(.90 * cu[-1], cu, de[o]); moy = sum(p.px.sum() for p in L) / sum(g.sum() for g in G)
        for a, p in enumerate(L):
            n, x, ar = np.bincount(p.c, G[a], p.nc), np.bincount(p.c, p.px, p.nc), np.bincount(p.c, p.aire, p.nc); z = (n > 0) & (p.taille < petit) & (x < expo * ref * ar) & (x < rend * moy * n); f += z.sum(); ft += int(n[z].sum()); G[a] = G[a] & ~z[p.c]
        for p, g in zip(L, G): r = np.array([len(g), g.sum(), p.px.sum(), p.px[~g].sum()]); s += r; RET["%d_%d" % p.cle] = ~g; print("   %-26s %-20s %7d -> %7d   pixels perdus %.3f %%" % (p.nom, p.mat, r[0], r[1], 100 * r[3] / max(r[2], 1)))
        T += s; print("   famille %-4s : %d -> %d (%d petites pieces entieres retirees, %d triangles), pixels perdus %.3f %%" % (fam, s[0], s[1], f, ft, 100 * s[3] / max(s[2], 1)))
    print("   %s niveau %d : %d -> %d triangles, pixels perdus %.3f %%" % (mod, q, T[0], T[1], 100 * T[3] / T[2])); np.savez_compressed(os.path.join(S.TRAVAIL, "retire_%s_L%d.npz" % (mod[7:], q)), **RET); return RET


def ecrit(mod, q, sortie):
    f = os.path.join(S.MODELES, "%s_LOD%d.gltf" % (mod, q)); m = Modele(f); RET = np.load(os.path.join(S.TRAVAIL, "retire_%s_L%d.npz" % (mod[7:], q))); j = copy.deepcopy(m.j); vues, acc, bloc, taille = [], [], [], [0]; deja = {}

    def pose(x, a0, cible=None, **k):
        x = np.ascontiguousarray(x); b = x.tobytes(); b += b"\0" * (-len(b) % 4); v = {"buffer": 0, "byteLength": x.nbytes, "byteOffset": taille[0]}
        if cible: v["target"] = cible
        a = {c: w for c, w in a0.items() if c not in ("bufferView", "byteOffset", "count", "min", "max")}; a.update(bufferView=len(vues), count=len(x), **k); vues.append(v); acc.append(a); bloc.append(b); taille[0] += len(b); return len(acc) - 1

    def copie(a):
        """Donnee reprise telle quelle : animations, peaux."""
        if a not in deja: A = m.j["accessors"][a]; deja[a] = pose(m.lit(a), A, m.j["bufferViews"][A["bufferView"]].get("target"), **{k: A[k] for k in ("min", "max") if k in A})
        return deja[a]
    usage = {}
    for i, n in enumerate(m.N):
        if "mesh" in n: usage.setdefault(n["mesh"], []).append(i)
    assert all(len(v) == 1 for v in usage.values()), "maillage partage"
    meshes, nouveau, compte = [], {}, [0, 0]
    for im, me in enumerate(m.j["meshes"]):
        P2 = []
        for k, p in enumerate(me["primitives"]):
            I = m.lit(p["indices"]).astype(np.int64).reshape(-1, 3); c = "%d_%d" % (usage[im][0], k); g = ~RET[c] if c in RET.files else np.ones(len(I), bool); assert len(g) == len(I); compte[0] += len(I); I = I[g]; compte[1] += len(I)
            if not len(I): continue
            u, r = np.unique(I.ravel(), return_inverse=True); r = r.ravel(); p2 = copy.deepcopy(p); A = m.j["accessors"]
            for nom, a in p["attributes"].items():
                x = m.lit(a)[u]; e = {"min": x.min(0).tolist(), "max": x.max(0).tolist()} if nom == "POSITION" else {}; p2["attributes"][nom] = pose(x, A[a], m.j["bufferViews"][A[a]["bufferView"]].get("target"), **e)
            a = dict(A[p["indices"]]); a["componentType"] = 5123 if len(u) <= 65535 else 5125; p2["indices"] = pose(r.astype(CT[a["componentType"]]), a, m.j["bufferViews"][A[p["indices"]]["bufferView"]].get("target")); P2.append(p2)
        if P2: nouveau[im] = len(meshes); m2 = {k: v for k, v in me.items() if k != "primitives"}; m2["primitives"] = P2; meshes.append(m2)
    j["meshes"] = meshes
    for n in j["nodes"]:
        if "mesh" in n:
            if n["mesh"] in nouveau: n["mesh"] = nouveau[n["mesh"]]
            else: print("   noeud vide a present :", n["name"]); del n["mesh"]; n.pop("skin", None)
    for a in j.get("animations", []):
        for s in a["samplers"]: s["input"], s["output"] = copie(s["input"]), copie(s["output"])
    for s in j.get("skins", []):
        if "inverseBindMatrices" in s: s["inverseBindMatrices"] = copie(s["inverseBindMatrices"])
    j["accessors"], j["bufferViews"] = acc, vues; b = b"".join(bloc); j["buffers"] = [dict(m.j["buffers"][0], byteLength=len(b))]; os.makedirs(sortie, exist_ok=True)
    brut = open(f, encoding="utf-8").read(); ind = 1 if "\n " in brut[:200] else None; ind = len(brut.split("\n")[1]) - len(brut.split("\n")[1].lstrip()) if ind else None
    with open(os.path.join(sortie, os.path.basename(f)), "w", encoding="utf-8", newline="\n") as o: json.dump(j, o, indent=("\t" if brut.split("\n")[1].startswith("\t") else ind) if ind else None, separators=(",", ":") if ind is None else None, ensure_ascii=False)
    open(os.path.join(sortie, m.j["buffers"][0]["uri"]), "wb").write(b); print("   ecrit %s : %d -> %d triangles, %.1f -> %.1f Mo" % (os.path.basename(f), *compte, len(m.b) / 1e6, len(b) / 1e6))


if __name__ == "__main__":
    A = [a for a in sys.argv[1:] if "=" not in a]; O = dict(a.split("=", 1) for a in sys.argv[1:] if "=" in a)
    if A[2] == "choisit": choisit(A[0], int(A[1]), float(O.get("expo", .05)), float(O["rend"]) if "rend" in O else None)
    else: ecrit(A[0], int(A[1]), A[3])
