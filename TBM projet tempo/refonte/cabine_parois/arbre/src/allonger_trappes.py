# -*- coding: utf-8 -*-
"""Trappes du train avant : redressees et rallongees jusqu'au bout du logement. A lancer apres exporter_train.py.
    python allonger_trappes.py <dossier des modeles> [<dossier de sortie>]
Les vraies trappes font 42 a 43 pouces, leur bout arriere est plie vers le bas et laisse derriere lui une sortie d'air noire de 4 a 5 pouces. Dans le jeu ce trou se voit et la trappe parait trop courte :
le bout plie est donc redresse a fleur du ventre, puis la trappe est coupee juste avant son bord arriere et ce bord recule de RALLONGE pouces en suivant la peau. Il reste un joint de 3 mm.
Une tole mince recouvre la bande de charniere derriere le pli : l'ombre cuite dans la texture, restee du bout plie, y dessinait une fausse fente sombre.
Tout se calcule en repere avion, trappes fermees. Partir des modeles sortis d'exporter_train.py : un modele deja rallonge est reconnu et laisse tel quel."""
import json, os, sys, glob
import numpy as np

PLI, TAN, BANDE, VOILE = -80.70, 0.22536, 1.10, 1.62            # pli : abscisse avion et tangente (12,7 degres) ; bande de charniere, restee droite ; au-dela de VOILE tout est du panneau plie
COUPE, RALLONGE, REPLI, PENTE = 5.70, 5.58, 0.27, 0.0179        # pouces derriere le pli : ou l'on coupe, de combien on recule ; part de texture relue en miroir sur la partie ajoutee ; pente de la peau du ventre
PEAU_X, PEAU_Y = [0.0, 1.57, 3.15, 4.72, 6.10, 6.50], [-25.13, -25.13, -25.12, -25.11, -25.08, -25.07]      # peau du ventre au droit du pli : distance a l'axe, hauteur
PLAQUE = [(4.93, 5.92, 0.30, 12.17), (5.92, 6.25, 0.30, 1.20), (5.92, 6.25, 4.80, 12.17)]; DESSOUS = 0.012      # tole de la bande : distance a l'axe et recul derriere le pli, autour du passage de la charniere ; hauteur sous la peau
T = {5121: np.uint8, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}; NC = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}


def rotation(q):
    x, y, z, w = np.asarray(q, float) / np.linalg.norm(q)
    return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])


def peau(x, a): return np.interp(np.abs(x), PEAU_X, PEAU_Y) + PENTE * (a - PLI)


def panneau(W, u):
    """W : sommets en pouces, repere avion (x, hauteur, abscisse), trappe fermee ; u : distance a la charniere. Rend ceux du panneau plie et leur recul derriere le pli."""
    s = np.maximum(0, PLI - W[:, 2]); h = W[:, 1] - peau(W[:, 0], W[:, 2]); return (s > 0) & (u > BANDE) & ~((u < VOILE) & (h > -TAN * s / 2)), s


def deplie(W, N, u):
    m, s = panneau(W, u); Q, M = W.copy(), N.copy(); Q[m, 1] += TAN * s[m]; M[m, 2] += TAN * M[m, 1]; P = peau(Q[:, 0], Q[:, 2]); v = (s > 0) & (u > BANDE) & (Q[:, 1] < P - .03); Q[v, 1] = P[v]      # v : bas du voile en pente, entre la bande et le panneau
    return Q, M / np.maximum(np.linalg.norm(M, axis=1), 1e-9)[:, None]


def allonge(P, N, U, I, coupe, rallonge):
    """P, N, U, I : positions (pouces, repere avion), normales, UV, triangles. Rend les memes, rallonges."""
    z0 = PLI - coupe; rec = np.array([0, -PENTE * rallonge, -rallonge]); ar = P[:, 2] < z0; Q, M, V = [*P.astype(float)], [*N.astype(float)], [*U.astype(float)]
    for i in np.where(ar)[0]: Q[i] = Q[i] + rec
    F, vus = [], {}

    def pose(p, n, u): Q.append(p); M.append(n / max(np.linalg.norm(n), 1e-9)); V.append(u); return len(Q) - 1

    for t in I:
        c = ar[t]
        if c.all() or not c.any(): F.append(tuple(t)); continue
        pts = P[t].astype(float); e1, e2 = pts[1] - pts[0], pts[2] - pts[0]; G = np.array([[e1 @ e1, e1 @ e2], [e1 @ e2, e2 @ e2]]); ab = np.linalg.lstsq(G, np.array([e1[2], e2[2]]), rcond=None)[0]
        d3 = ab[0] * e1 + ab[1] * e2; dv = (ab[0] * (U[t[1]] - U[t[0]]) + ab[1] * (U[t[2]] - U[t[0]])) / max(d3[2], 1e-9)          # variation des UV par pouce de charniere
        av, de, pq = [], [], {}
        for k in range(3):
            a, b = int(t[k]), int(t[(k + 1) % 3])
            (de if ar[a] else av).append(a)
            if ar[a] != ar[b]:
                w = (z0 - P[a][2]) / (P[b][2] - P[a][2]); p = P[a] + w * (P[b] - P[a]); n = N[a] + w * (N[b] - N[a]); u = U[a] + w * (U[b] - U[a]); cle = (min(a, b), max(a, b))
                if cle not in vus: vus[cle] = (pose(p, n, u), pose(p + rec, n, u))
                f, r = vus[cle]; av.append(f); de.append(r); pq["p" if ar[b] else "q"] = (p, n, u)
        for L in (av, de): F += [(L[0], L[j], L[j + 1]) for j in range(1, len(L) - 1)]
        (p, n, u), (q, m, v) = pq["p"], pq["q"]; long_ = lambda z: np.array([z[0], z[1], -PENTE * z[1]]); du = dv * REPLI * rallonge
        s = [pose(q, long_(m), v), pose(p, long_(n), u), pose(p + rec, long_(n), u + du), pose(q + rec, long_(m), v + du)]; F += [(s[0], s[1], s[2]), (s[0], s[2], s[3])]
    return np.array(Q), np.array(M), np.array(V, np.float32), np.array(F, np.uint32)


def plaque(P, N, U, I, Q, M, V, F):
    """P..I : trappe redressee avant allongement, Q..F : apres. Ajoute la tole de la bande, avec la texture du panneau voisin."""
    c, h = P[I].mean(1), 0; s, ax = PLI - c[:, 2], np.abs(c[:, 0]); n = np.cross(P[I[:, 1]] - P[I[:, 0]], P[I[:, 2]] - P[I[:, 0]]); n /= np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]
    z = I[(n[:, 1] < -.9) & (s > .3) & (s < COUPE) & (ax < 4.9) & (np.abs(c[:, 1] - peau(c[:, 0], c[:, 2])) < .06)]
    if len(z) < 2: return Q, M, V, F                                  # niveau lointain : panneau en un seul morceau, pas de bande a recouvrir
    v = np.unique(z); K = np.linalg.lstsq(np.c_[np.abs(P[v, 0]), P[v, 2], np.ones(len(v))], U[v], rcond=None)[0]; cote = np.sign(np.median(P[:, 0])); q, m, u, f = [], [], [], []
    for a, b, d, e in PLAQUE:
        k = len(Q) + len(q)
        for x, r in ((a, d), (b, d), (b, e), (a, e)):
            y = PLI - r; q.append((cote * x, peau(x, y) - DESSOUS, y)); m.append((0, -1, PENTE)); u.append(np.array([9.86 - x, PLI - (.7 + 4.4 * r / 12.17), 1]) @ K)      # texture : meme peinture, relue en miroir dans le panneau
        t = [(k, k + 1, k + 2), (k, k + 2, k + 3)]; w = np.cross(np.subtract(q[-3], q[-4]), np.subtract(q[-2], q[-4]))[1] < 0; f += t if w else [j[::-1] for j in t]
    return np.vstack([Q, q]), np.vstack([M, m]), np.vstack([V, np.array(u, np.float32)]).astype(np.float32), np.vstack([F, np.array(f, np.uint32)]).astype(np.uint32)


def trappe(P, N, U, I, R, O):
    """Une trappe du modele : R, O = rotation et origine du noeud, trappe fermee."""
    W, X, u = (P @ R.T + O) / .0254, N @ R.T, P[:, 2] / .0254; fin = PLI - W[:, 2].min(); loin = fin < 6.5                  # niveau le plus lointain : bord deja simplifie
    if loin: m = W[:, 2] < PLI; W[m, 1] = peau(W[m, 0], W[m, 2])
    else: W, X = deplie(W, X, u)
    c, r = (min(COUPE, fin - .3), RALLONGE + 6.65 - fin) if loin else (COUPE, RALLONGE)
    Q, M, V, F = allonge(W, X, U, I, c, r)
    if not loin: Q, M, V, F = plaque(W, X, U, I, Q, M, V, F)
    return ((Q * .0254 - O) @ R).astype(np.float32), (M @ R).astype(np.float32), V, F, (PLI - Q[:, 2].min())


def fichier(f, sortie):
    g = json.load(open(f, encoding="utf-8")); src = os.path.join(os.path.dirname(f), g["buffers"][0]["uri"]); B = open(src, "rb").read(); A, W = g["accessors"], g["bufferViews"]; ferme = {}

    def lit(i):
        a = A[i]; v = W[a["bufferView"]]; t = np.dtype(T[a["componentType"]]); n = NC[a["type"]]; pas = v.get("byteStride") or n * t.itemsize
        return np.ndarray((a["count"], n), t, B, v.get("byteOffset", 0) + a.get("byteOffset", 0), (pas, t.itemsize)).copy()

    for a in g["animations"]:                                      # premiere cle : train rentre, trappes fermees
        for c in a["channels"]: ferme.setdefault(g["nodes"][c["target"]["node"]]["name"], {})[c["target"]["path"]] = lit(a["samplers"][c["sampler"]]["output"])[0]
    neuf, bilan = {}, []
    for n in g["nodes"]:
        if "mesh" not in n or not n["name"].startswith(("TRAIN_PORTE_D", "TRAIN_PORTE_G")): continue
        k0 = ferme[n["name"][:13]]; R, O = rotation(k0["rotation"]), k0["translation"].astype(float); assert not any(x in n for x in ("translation", "rotation", "scale", "matrix")), n["name"]
        for q in g["meshes"][n["mesh"]]["primitives"]:
            z = q["attributes"]; assert set(z) == {"POSITION", "NORMAL", "TEXCOORD_0"}, z; P = lit(z["POSITION"]).astype(float); I = lit(q["indices"]).reshape(-1, 3).astype(int); lo = PLI - ((P @ R.T + O)[:, 2] / .0254).min()
            if lo > 10: bilan.append("%s deja rallongee" % n["name"]); continue
            assert 5.4 < lo < 6.8, (n["name"], lo)
            k = [z["POSITION"], z["NORMAL"], z["TEXCOORD_0"], q["indices"]]; assert not any(sum(x in (*r["attributes"].values(), r["indices"]) for m in g["meshes"] for r in m["primitives"]) > 1 for x in k), "accesseur partage"
            *S, bord = trappe(P, lit(k[1]).astype(float), lit(k[2]), I, R, O); neuf.update(zip(k, (S[0], S[1], S[2], S[3].reshape(-1, 1)))); bilan.append("%s %d -> %d triangles, bord a %.2f du pli" % (n["name"], len(I), len(S[3]), bord))
    if neuf:
        D = bytearray(); V2 = []                                   # un bloc par accesseur touche, les autres vues recopiees telles quelles
        for i, v in enumerate(W):
            while len(D) % 4: D.append(0)
            w = dict(v, byteOffset=len(D)); D += B[v.get("byteOffset", 0):v.get("byteOffset", 0) + v["byteLength"]]; V2.append(w)
        for i, X in neuf.items():
            a = A[i]; cible = 34963 if X.dtype == np.uint32 else 34962
            if X.dtype == np.uint32 and X.max() < 65535: X = X.astype(np.uint16); a["componentType"] = 5123
            elif X.dtype == np.uint32: a["componentType"] = 5125
            while len(D) % 4: D.append(0)
            V2.append({"buffer": 0, "byteOffset": len(D), "byteLength": X.nbytes, "target": cible}); D += X.tobytes(); a["bufferView"] = len(V2) - 1; a["count"] = len(X); a.pop("byteOffset", None)
            if "min" in a: a["min"], a["max"] = [float(x) for x in X.min(0)], [float(x) for x in X.max(0)]
        sert = sorted({a["bufferView"] for a in A if "bufferView" in a} | {im["bufferView"] for im in g.get("images", []) if "bufferView" in im}); D2 = bytearray(); W2 = []
        for i in sert:
            while len(D2) % 4: D2.append(0)
            v = V2[i]; W2.append(dict(v, byteOffset=len(D2))); D2 += D[v["byteOffset"]:v["byteOffset"] + v["byteLength"]]
        num = {i: k for k, i in enumerate(sert)}
        for a in [*A, *g.get("images", [])]:
            if "bufferView" in a: a["bufferView"] = num[a["bufferView"]]
        g["bufferViews"] = W2; g["buffers"][0]["byteLength"] = len(D2); os.makedirs(sortie, exist_ok=True); s = os.path.join(sortie, os.path.basename(f)); b = os.path.join(sortie, os.path.basename(src))
        open(b + ".neuf", "wb").write(bytes(D2)); open(s + ".neuf", "w", encoding="utf-8", newline="\n").write(json.dumps(g, ensure_ascii=False, separators=(",", ":"))); os.replace(b + ".neuf", b); os.replace(s + ".neuf", s)
    print(os.path.basename(f), ":", " ; ".join(bilan) or "pas de trappe")


if __name__ == "__main__":
    d = sys.argv[1]; s = sys.argv[2] if len(sys.argv) > 2 else d
    for f in sorted(glob.glob(os.path.join(d, "TBM960_TRAIN_LOD*.gltf"))): fichier(f, s)
