# -*- coding: utf-8 -*-
"""Controle independant : fuselage d'origine = fuselage allege + pieces reprises par TBM960_POSTE, triangle par triangle (positions dans l'avion, UV, normales), a chaque niveau.
python controle.py"""
import os, sys, collections
import numpy as np
from gltf_np import Modele
T = "H:/TBM 980/TBM 960/TBM projet tempo/"; SRC, SOR = T + "avion/projet/model/", T + "poste/sortie/"
MAL = []


def dit(ok, x): print("   ", "ok   " if ok else "ECHEC", x); None if ok else MAL.append(x)


def triangles(M, mats=None):
    """tableau (n, 27) : 3 sommets x (position, normale, uv, 0), un tableau par matiere"""
    R = {}; W = M.mondes()
    for i, n in enumerate(M.N):
        if "mesh" not in n: continue
        for p in M.j["meshes"][n["mesh"]]["primitives"]:
            m = M.j["materials"][p["material"]]["name"]
            if mats and m not in mats: continue
            a = p["attributes"]; P = M.lit(a["POSITION"]).astype(float) @ W[i][:3, :3].T + W[i][:3, 3]; No = M.lit(a["NORMAL"]).astype(float); No = No / (127. if No.max() > 2 else 1.) @ W[i][:3, :3].T; U = M.lit(a["TEXCOORD_0"]).astype(float); I = M.lit(p["indices"]).astype(np.int64).reshape(-1, 3); V = np.c_[P, No, U]
            R.setdefault(m, []).append(V[I].reshape(len(I), 24))
    return {m: np.concatenate(L) for m, L in R.items()}


def retire(A, B, tol=2e-6):
    """retire de A les triangles de B (memes positions, a tol pres, meme sens) ; rend (reste de A, triangles de B sans pareil, ecarts maxi position, normale, uv des paires)"""
    from collections import defaultdict
    def cle(X, d): C = np.stack([X[:, 0:3], X[:, 8:11], X[:, 16:19]], 1); c = C.mean(1); return np.floor(c / 1e-4 + d).astype(np.int64)
    libreA = np.ones(len(A), bool); libreB = np.ones(len(B), bool); ec = [0., 0., 0.]
    for d in (.5, 0., .25, .75):
        D = defaultdict(list)
        for i, k in zip(np.nonzero(libreA)[0], map(tuple, cle(A[libreA], d))): D[k].append(i)
        for j, k in zip(np.nonzero(libreB)[0], map(tuple, cle(B[libreB], d))):
            best = None
            for i in D.get(k, ()):
                if not libreA[i]: continue
                a, b = A[i].reshape(3, 8), B[j].reshape(3, 8)
                for r in range(3):
                    x = np.roll(b, r, 0); e = np.abs(a[:, :3] - x[:, :3]).max()
                    if e <= tol:
                        f = np.abs(a[:, 6:] - x[:, 6:]).max(); g = np.abs(a[:, 3:6] - x[:, 3:6]).max(); s = (f + g, i, e, g, f)
                        if best is None or s < best: best = s
            if best: _, i, e, g, f = best; libreA[i] = False; libreB[j] = False; ec = [max(ec[0], e), max(ec[1], g), max(ec[2], f)]
    return A[libreA], B[libreB], ec


def main():
    tot = {}
    for q in range(5):
        print("niveau", q); a, b = Modele(SRC + "TBM960_FUSELAGE_LOD%d.gltf" % q), Modele(SOR + "fuselage/TBM960_FUSELAGE_LOD%d.gltf" % q)
        # 1. ce qui n'est pas touche est identique au bit pres
        na, nb = [n["name"] for n in a.N], [n["name"] for n in b.N]; dit(set(nb) <= set(na), "noeuds de la copie tous connus ; retires : %s" % sorted(set(na) - set(nb)))
        ok = touche = 0; diff = collections.Counter()
        for n in b.N:
            m = a.N[na.index(n["name"])]
            for k in ("translation", "rotation", "scale", "matrix"): assert n.get(k) == m.get(k), n["name"]
            if "mesh" not in n: continue
            pa, pb = a.j["meshes"][m["mesh"]]["primitives"], b.j["meshes"][n["mesh"]]["primitives"]; da = {a.j["materials"][p["material"]]["name"]: p for p in pa}
            assert len(da) == len(pa), "matiere en double dans " + n["name"]
            for p in pb:
                r = da[b.j["materials"][p["material"]]["name"]]; meme = set(p["attributes"]) == set(r["attributes"]) and all(np.array_equal(a.lit(r["attributes"][x]), b.lit(p["attributes"][x])) for x in p["attributes"]) and np.array_equal(a.lit(r["indices"]), b.lit(p["indices"]))
                ok += meme; touche += not meme
                if not meme: diff[n["name"] + "/" + b.j["materials"][p["material"]]["name"]] += 1
        dit(sum(diff.values()) <= 2, "%d primitives identiques au bit pres, %d retaillees : %s" % (ok, touche, dict(diff)))
        an = lambda M: [(x["name"], [(M.N[c["target"]["node"]]["name"], c["target"]["path"], M.lit(x["samplers"][c["sampler"]]["input"]).tobytes(), M.lit(x["samplers"][c["sampler"]]["output"]).tobytes()) for c in x["channels"]]) for x in M.j.get("animations", [])]
        dit(an(a) == an(b), "%d animations du fuselage inchangees" % len(an(b))); dit(a.j["materials"] == b.j["materials"] or [m for m in b.j["materials"] if m not in a.j["materials"]] == [], "matieres inchangees")
        # 2. bilan des triangles
        TA, TB = triangles(a), triangles(b); P = Modele(SOR + "model/TBM960_POSTE_LOD%d.gltf" % q) if q < 4 else None; TP = triangles(P) if P else {}; NA, NB = sum(map(len, TA.values())), sum(map(len, TB.values())); reste = []
        for m in TA:
            if m in TB and len(TA[m]) == len(TB[m]) and np.array_equal(TA[m], TB[m]): continue
            r, s, e = retire(TA[m], TB.get(m, np.zeros((0, 24)))); dit(not len(s), "%s : %d = %d gardes + %d retires ; ecarts position %.1e normale %.1e uv %.1e" % (m, len(TA[m]), len(TB.get(m, ())), len(r), *e)); reste.append((m, r))
        R = np.concatenate([r for _, r in reste]) if reste else np.zeros((0, 24)); Q = np.concatenate([x for m, x in TP.items() if m not in ("TBM960_POSTE_COLLISION", "TBM960_POSTE_CLIC")]) if TP else np.zeros((0, 24)); r, s, e = retire(R, Q)
        print("    fuselage %d = %d + %d retires ; poste %d visibles (%d avec les zones invisibles) ; repris a l'identique %d, neufs %d, remplaces %d ; ecart au repos : position %.1e m, normale %.1e, uv %.1e" % (NA, NB, len(R), len(Q), sum(map(len, TP.values())), len(Q) - len(s), len(s), len(r), *e)); dit(NA == NB + len(R) and e[0] < 1e-7 and e[1] < 1e-5 and e[2] < 1e-6, "bilan juste, pieces reprises sans aucun deplacement"); tot[q] = (NA, NB, len(R), len(Q), len(Q) - len(s), len(s), len(r))
        if len(r): c = np.stack([r[:, 0:3], r[:, 8:11], r[:, 16:19]], 1).reshape(-1, 3) / .0254; print("    triangles remplaces : boite H en pouces", np.round(c.min(0), 2), np.round(c.max(0), 2))
    print("\n%d echecs" % len(MAL), MAL); return tot


if __name__ == "__main__": main()
