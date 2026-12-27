# -*- coding: utf-8 -*-
"""Films poses sur la tole (immatriculation) : de loin, la tole est simplifiee et passait par endroits au-dessus du film ; les lettres y perdaient des morceaux.
On mesure la hauteur du film au-dessus de la tole et, s'il en touche une partie, on le souleve de ce qu'il faut. Sans effet s'il est deja assez haut.
python films.py <dossier des modeles>"""
import json, os, sys
import numpy as np
from gltf_np import Modele
import decoupe as DC

FILMS = [("%s_LOD%d.gltf" % (m, q), film, DC.matieres(l), mini) for m, film, l in (("TBM960_FUSELAGE", "Registration_Number", DC.PEAUX), ("TBM960_EMPENNAGE", "Registration_Number_Derive", "Q")) for q, mini in ((1, .3), (2, .5), (3, 1.0))]      # modele, matiere du film, matieres de la tole, hauteur au moins (mm)


def hauteurs(P, N, T, portee=.03):
    """hauteur de chaque point P au-dessus des triangles T, le long de sa normale N (metres ; nan : pas de tole en face)"""
    A, B, C = T[:, 0], T[:, 1], T[:, 2]; n = np.cross(B - A, C - A); l = np.linalg.norm(n, axis=1); k = l > 1e-12; T, A, B, C, n = T[k], A[k], B[k], C[k], n[k] / l[k, None]; c = T.mean(1); R = np.linalg.norm(T - c[:, None], axis=2).max(1); H = np.full(len(P), np.nan)
    for i, (p, q) in enumerate(zip(P, N)):
        k = np.nonzero((np.linalg.norm(c - p, axis=1) < R + portee) & (np.abs(n @ q) > .5))[0]
        if not len(k): continue
        d = ((A[k] - p) * n[k]).sum(1) / (n[k] @ q); X = p + d[:, None] * q; dedans = np.abs(d) < portee
        for u, v in ((A[k], B[k]), (B[k], C[k]), (C[k], A[k])): dedans &= (np.cross(v - u, X - u) * n[k]).sum(1) > -1e-9
        if dedans.any(): z = -d[dedans]; H[i] = z[np.abs(z).argmin()]
    return H


def mesure(m, film, tole, nb=1200):
    """{(noeud, primitive): hauteurs en mm d'un semis de points}"""
    L = list(m.morceaux()); S = np.concatenate([X[I] for n, k, mt, X, I in L if mt.get("name") in tole]); r = np.random.default_rng(0); R = {}
    for n, k, mt, X, I in L:
        if mt.get("name") != film: continue
        T = X[I]; w = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); a = np.linalg.norm(w, axis=1); q = r.choice(len(T), nb, p=a / a.sum()); b = r.dirichlet((1, 1, 1), nb); P = np.concatenate([np.einsum("kb,kbd->kd", b, T[q]), T.mean(1)]); N = np.concatenate([w[q] / a[q, None], w / np.maximum(a, 1e-15)[:, None]]); z = (S.max(1) > P.min(0) - .05).all(1) & (S.min(1) < P.max(0) + .05).all(1)
        R[n, k] = hauteurs(P, N, S[z]) * 1000
    return R


def souleve(f, film, tole, mini):
    if not os.path.exists(f): return "pas de modele"
    m = Modele(f); R = mesure(m, film, tole); D = {k: (mini - np.nanmin(h) + .15) * .001 for (n, k), h in R.items() if np.isfinite(h).any() and np.nanmin(h) < mini}
    if not D: return "%d films, tous assez hauts" % len(R)
    p = os.path.join(os.path.dirname(f), m.j["buffers"][0]["uri"]); b = bytearray(m.b); j = m.j; faits = set()
    for (i, k), d in D.items():
        at = j["meshes"][m.N[i]["mesh"]]["primitives"][k]["attributes"]; ac = at["POSITION"]; assert ac not in faits, "film partage"; faits.add(ac); assert sum(q["attributes"]["POSITION"] == ac for M in j["meshes"] for q in M["primitives"]) == 1
        X = m.lit(ac).astype(np.float64) + d * m.lit(at["NORMAL"]).astype(np.float64); A = j["accessors"][ac]; v = j["bufferViews"][A["bufferView"]]; o = v.get("byteOffset", 0) + A.get("byteOffset", 0); Y = X.astype(np.float32); b[o:o + Y.nbytes] = Y.tobytes(); A["min"], A["max"] = [float(q) for q in Y.min(0)], [float(q) for q in Y.max(0)]
    for q, t in ((p, bytes(b)), (f, json.dumps(j, ensure_ascii=False, separators=(",", ":")).encode("utf-8"))): open(q + ".neuf", "wb").write(t); os.replace(q + ".neuf", q)
    R2 = mesure(Modele(f), film, tole); bas = min(np.nanmin(h) for h in R2.values()); assert bas > 0, (f, bas); return "%d films souleves de %.1f a %.1f mm ; le plus bas passe a %.2f mm" % (len(D), min(D.values()) * 1000, max(D.values()) * 1000, bas)


def tout(dossier): return ["%s, %s : %s" % (f[:-5], film, souleve(os.path.join(dossier, f), film, tole, mini)) for f, film, tole, mini in FILMS]


if __name__ == "__main__": print("\n".join(tout(sys.argv[1])))
