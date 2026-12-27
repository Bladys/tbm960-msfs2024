# -*- coding: utf-8 -*-
"""Compare chaque niveau de détail au niveau 0, vu de six côtés et de quatre angles, sur les fichiers exportés : contour, trous, profondeur.
    python verifier_niveaux.py <dossier model> [mm=4] [image=dossier]
Pour chaque direction, les faces tournées vers l'œil sont dessinées avec leur distance (comme dans le jeu, l'envers ne se voit pas).
  contour  : part de l'aire du niveau 0 couverte par un seul des deux niveaux, au-delà d'un pixel de tolérance
  trous    : part de l'aire où le niveau n ne montre plus rien
  percé    : part de l'aire où l'on voit au moins 60 mm plus loin que la face du niveau 0
La taille à l'écran où le niveau sert (seuil du .xml) donne ce que cela fait en pixels sur un écran de 1440 lignes."""
import sys, os, re
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [ICI, os.path.join(ICI, "..", "..", "commun")]; sys.dont_write_bytecode = True
import chemin, numpy as np
from verifier_export import G
from verifier_pente import mondes

A = sys.argv[1:]; D = A[0]; Q = dict(a.split("=", 1) for a in A[1:]); PAS = float(Q.get("mm", 4)) / 1000; r = np.random.default_rng(3)
VUES = {"droite": (-1, 0, 0), "gauche": (1, 0, 0), "avant": (0, 0, 1), "arriere": (0, 0, -1), "dessus": (0, 1, 0), "3/4 AV G": (1, .7, 1), "3/4 AV D": (-1, .7, 1), "3/4 AR G": (1, .7, -1), "3/4 AR D": (-1, .7, -1)}


def triangles(f, etat):
    g = G(f); W = mondes(g, etat); L = []; M0 = np.linalg.inv(W[g.id["GROUPE_PARC_PLACE"]])
    for i, n in enumerate(g.N):
        if "mesh" not in n or n["name"].startswith("CLIC_") or "VOYANT" in n["name"] or "VITRES" in n["name"]: continue
        for p in g.j["meshes"][n["mesh"]]["primitives"]:
            a = p["attributes"]; X = g.acc(a["POSITION"]).astype(float); T = g.acc(p["indices"])[:, 0].astype(int).reshape(-1, 3)
            if "skin" in n:
                s = g.j["skins"][n["skin"]]; B = g.acc(s["inverseBindMatrices"]).reshape(-1, 4, 4).transpose(0, 2, 1).astype(float); M = np.array([W[o] @ b for o, b in zip(s["joints"], B)]); w, jt = g.acc(a["WEIGHTS_0"]).astype(float), g.acc(a["JOINTS_0"]).astype(int); MM = sum(w[:, k, None, None] * M[jt[:, k]] for k in range(4)); X = np.einsum("nij,nj->ni", MM[:, :3, :3], X) + MM[:, :3, 3]
            else: X = X @ W[i][:3, :3].T + W[i][:3, 3]
            L.append((X @ M0[:3, :3].T + M0[:3, 3])[T])
    return np.concatenate(L)


def carte(T, d, cadre, pas):
    """distance de la face visible à chaque pixel (inf : rien)"""
    d = np.asarray(d, float) / np.linalg.norm(d); h = np.array([0, 1.0, 0]) if abs(d[1]) < .9 else np.array([0, 0, 1.0]); u = np.cross(h, d); u /= np.linalg.norm(u); v = np.cross(d, u); N = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); T = T[N @ d > 1e-12]
    P = np.stack([T @ u, T @ v], -1); Z = -(T @ d); (x0, y0), (x1, y1) = cadre(u, v); W_, H_ = int((x1 - x0) / pas) + 1, int((y1 - y0) / pas) + 1; m = np.full(W_ * H_, np.inf); e = np.abs(P - np.roll(P, 1, 1)).max((1, 2)) / pas; k = np.ceil(1.4 ** np.ceil(np.log(np.maximum(e * 1.6, 1)) / np.log(1.4))).astype(int)
    for q in np.unique(k):
        i, j = np.meshgrid(np.arange(q + 1), np.arange(q + 1)); f = i + j <= q; B = np.stack([i[f], j[f], q - i[f] - j[f]], 1) / q; S = np.nonzero(k == q)[0]; n = max(1, 400000 // len(B))
        for a in range(0, len(S), n):
            s = S[a:a + n]; X = np.einsum("kb,tbd->tkd", B, P[s]).reshape(-1, 2); z = (Z[s] @ B.T).ravel(); c = ((X[:, 1] - y0) / pas).astype(int) * W_ + ((X[:, 0] - x0) / pas).astype(int); np.minimum.at(m, c, z)
    return m.reshape(H_, W_)


def gros(m, n=1):
    for _ in range(n):
        q = m.copy(); q[1:] |= m[:-1]; q[:-1] |= m[1:]; q[:, 1:] |= m[:, :-1]; q[:, :-1] |= m[:, 1:]; m = q
    return m


if __name__ == "__main__":
    tx = open(os.path.join(D, "TBM960_GROUPE_PARC.xml"), encoding="utf-8").read(); seuil = [float(a) for a, _ in re.findall(r'minSize="([\d.]+)" ModelFile="([^"]+)"', tx)]; ko = 0
    for nom, etat in (("rangé", {"GPU_CABLE": 0.0}), ("capot ouvert, câble branché", {"GPU_CABLE": 100, "GPU_CAPOT": 100, "GPU_TIMON": 100})):
        T0 = triangles(os.path.join(D, "TBM960_GROUPE_PARC_LOD0.gltf"), etat); lo, hi = T0.min((0, 1)) - .15, T0.max((0, 1)) + .15; C = np.array([[(lo, hi)[i][0], (lo, hi)[j][1], (lo, hi)[k][2]] for i in (0, 1) for j in (0, 1) for k in (0, 1)]); cadre = lambda u, v: (((C @ u).min(), (C @ v).min()), ((C @ u).max(), (C @ v).max())); R = {n: carte(T0, d, cadre, PAS) for n, d in VUES.items()}; print("ETAT", nom)
        for q in range(1, 9):
            f = os.path.join(D, "TBM960_GROUPE_PARC_LOD%d.gltf" % q)
            if not os.path.exists(f): break
            T = triangles(f, etat); pire = [0, 0, 0]; L = []
            for n, d in VUES.items():
                a, b = R[n], carte(T, d, cadre, PAS); ma, mb = np.isfinite(a), np.isfinite(b); aire = ma.sum(); plus, moins = mb & ~gros(ma), ma & ~gros(mb); k = np.isfinite(a) & np.isfinite(b); perce = np.zeros_like(ma); perce[k] = b[k] - a[k] > .060
                voisins = a.copy()                                            # au bord d'une pièce, un pixel d'écart suffit à voir l'arrière-plan : on compare au plus lointain des voisins du niveau 0
                for ax in (0, 1):
                    for s in (-1, 1): z = np.roll(a, s, ax); voisins = np.maximum(voisins, np.where(np.isfinite(z), z, 1e9))
                perce &= b - np.minimum(voisins, 1e9) > .060; v = (100 * plus.sum() / aire, 100 * moins.sum() / aire, 100 * perce.sum() / aire); L.append("%s %.1f/%.1f/%.1f" % (n, *v)); pire = [max(x, y) for x, y in zip(pire, v)]
            h = seuil[q - 1] / 100 * 1440 if q - 1 < len(seuil) else 0; borne = {1: 1.5, 2: 4, 3: 9, 4: 18}.get(q, 20); bon = max(pire) <= borne; ko += not bon; print("  niveau %d (%6d triangles, au plus %4.0f px de haut) %s en trop / en moins / percé, en %% : pire %.1f / %.1f / %.1f ; %s" % (q, len(T), h, "ok   " if bon else "ECHEC", *pire, " ; ".join(L)))
    print("RESULTAT :", "%d niveau(x) hors tolérance" % ko if ko else "les niveaux tiennent leur contour")
