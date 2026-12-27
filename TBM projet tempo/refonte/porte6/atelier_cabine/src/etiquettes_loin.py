# -*- coding: utf-8 -*-
"""Etiquettes exterieures du fuselage au niveau 1. L'export ne les gardait qu'au niveau 0 : elles disparaissaient d'un coup a 7,7 m de l'avion. Depuis la coupe en quatre modeles, l'exporteur les pose lui-meme ; cette etape reste en filet.
On reprend celles du niveau 0 qui regardent vers le dehors, dans les memes noeuds, et on les souleve si la tole simplifiee du niveau 1 passe au-dessus d'elles.
Sans effet si le niveau 1 les a deja.   python etiquettes_loin.py <dossier des modeles>"""
import copy, json, os, sys
import numpy as np
from gltf_np import Modele
from films import hauteurs
import decoupe as DC

MATIERE = "TBM960_ETIQUETTES"; DEHORS = .5; VENTRE = -.6; MINI = .3; TOLES = DC.matieres(DC.PEINTES + "PT") + ("TBM960_SOUTE", "TBM960_TRAIN_PRINCIPAL", "TBM960_VOILURE", "TBM960_AILE")      # composante laterale de la normale, ou normale vers le bas sous cette hauteur (m) ; hauteur minimale au-dessus de la tole, mm


def ilots(X, I):
    """numero de morceau de chaque triangle, sommets confondus soudes"""
    u, inv = np.unique(np.round(X, 5), axis=0, return_inverse=True); K = inv.reshape(-1)[I]; p = np.arange(len(u))
    while True:
        q = p.copy(); np.minimum.at(q, K.ravel(), np.repeat(p[K].min(1), 3)); q = q[q]
        if (q == p).all(): return p[K[:, 0]]
        p = q


def choisies(m):
    """[(noeud, primitive, triangles gardes, sommets monde, indices)] : morceaux dont la face regarde vers le dehors de l'avion"""
    R = []
    for n, (i, k), mt, X, I in m.morceaux():
        if mt.get("name") != MATIERE or not len(I): continue
        g = ilots(X, I); T = X[I]; w = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); garde = np.zeros(len(I), bool)
        for q in np.unique(g):
            z = g == q; v = w[z].sum(0); v = v / (np.linalg.norm(v) + 1e-30); c = T[z].reshape(-1, 3); c = (c.min(0) + c.max(0)) / 2; garde |= z & (v[0] * np.sign(c[0]) > DEHORS or v[1] < -DEHORS and c[1] < VENTRE)
        if garde.any(): R.append((n, i, k, garde, X, I))
    return R


def ajoute(f0, f1):
    m0, m1 = Modele(f0), Modele(f1); j0, j = m0.j, m1.j
    if any(x["name"] == MATIERE for x in j["materials"]): return "deja presentes"
    if not any(x["name"] == MATIERE for x in j0["materials"]) or not choisies(m0): return "aucune qui se voie de dehors"
    ix = {n["name"]: i for i, n in enumerate(m1.N)}; W0, W1 = m0.mondes(), m1.mondes(); L = choisies(m0); b = bytearray(m1.b); toles = np.concatenate([X[I] for n, k, mt, X, I in m1.morceaux() if mt.get("name") in TOLES])
    # matiere, avec sa texture et son image
    mt = copy.deepcopy(next(x for x in j0["materials"] if x["name"] == MATIERE))

    def textures(d):
        for k, v in d.items():
            if isinstance(v, dict):
                if k.endswith("Texture") and "index" in v:
                    t = copy.deepcopy(j0["textures"][v["index"]])

                    def image(s):
                        im = j0["images"][s]; deja = [q for q, x in enumerate(j["images"]) if x.get("uri") == im.get("uri")]
                        if deja: return deja[0]
                        j["images"].append(copy.deepcopy(im)); return len(j["images"]) - 1
                    if "source" in t: t["source"] = image(t["source"])
                    for e in t.get("extensions", {}).values():
                        if "source" in e: e["source"] = image(e["source"])
                    j["textures"].append(t); v["index"] = len(j["textures"]) - 1
                else: textures(v)
    textures(mt); j["materials"].append(mt); im = len(j["materials"]) - 1
    for e in j0.get("extensionsUsed", []):
        if e in json.dumps(mt) and e not in j["extensionsUsed"]: j["extensionsUsed"].append(e)

    def pose(x, cible, genre, bornes=False):
        while len(b) % 4: b.append(0)
        j["bufferViews"].append({"buffer": 0, "byteLength": x.nbytes, "byteOffset": len(b), "target": cible}); a = {"bufferView": len(j["bufferViews"]) - 1, "componentType": {np.dtype(np.float32): 5126, np.dtype(np.uint32): 5125, np.dtype(np.uint16): 5123}[x.dtype], "count": len(x) if genre != "SCALAR" else x.size, "type": genre}
        if bornes: a["min"], a["max"] = [float(v) for v in x.min(0)], [float(v) for v in x.max(0)]
        b.extend(x.tobytes()); j["accessors"].append(a); return len(j["accessors"]) - 1
    total, monte, bas = 0, [], []
    for n, i, k, garde, X, I in L:
        assert n in ix and np.allclose(W0[i], W1[ix[n]], atol=1e-5), "noeud %s absent ou deplace au niveau 1" % n; assert sum(q.get("mesh") == m1.N[ix[n]]["mesh"] for q in m1.N) == 1, "maillage partage : " + n
        p = m0.j["meshes"][m0.N[i]["mesh"]]["primitives"][k]; J = I[garde]; u, r = np.unique(J, return_inverse=True); r = r.reshape(-1, 3); P, N, U = (np.asarray(m0.lit(p["attributes"][q]))[u].astype(np.float32) for q in ("POSITION", "NORMAL", "TEXCOORD_0"))
        A = np.linalg.inv(W0[i][:3, :3]); Y = X[u]; g = ilots(X, J); d = np.zeros((len(u), 3))                        # hauteur de chaque morceau au-dessus de la tole du niveau 1, puis deplacement
        for q in np.unique(g):
            z = np.unique(r[g == q]); T = X[J[g == q]]; w = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]).sum(0); w /= np.linalg.norm(w); c = np.concatenate([Y[z], T.mean(1)]); h = hauteurs(c, np.repeat(w[None], len(c), 0), toles) * 1000
            if np.isfinite(h).any():
                e = max(0., MINI - np.nanmin(h)); assert e < 12, (n, "etiquette trop loin sous la tole", e); d[z] = w * e / 1000; bas.append(np.nanmin(h) + e); monte.append(e)
        P = (P + d @ A.T).astype(np.float32); ind = r.reshape(-1).astype(np.uint16 if len(u) < 65535 else np.uint32); total += len(J)
        j["meshes"][m1.N[ix[n]]["mesh"]]["primitives"].append({"attributes": {"POSITION": pose(P, 34962, "VEC3", True), "NORMAL": pose(N, 34962, "VEC3"), "TEXCOORD_0": pose(U, 34962, "VEC2")}, "indices": pose(ind, 34963, "SCALAR"), "material": im})
    j["buffers"][0]["byteLength"] = len(b); q1 = os.path.join(os.path.dirname(f1), j["buffers"][0]["uri"])
    for q, t in ((q1, bytes(b)), (f1, json.dumps(j, ensure_ascii=False, separators=(",", ":")).encode("utf-8"))): open(q + ".neuf", "wb").write(t); os.replace(q + ".neuf", q)
    v = Modele(f1); n1 = sum(len(I) for n, k, x, X, I in v.morceaux() if x.get("name") == MATIERE); assert n1 == total, (n1, total)
    return "%d triangles sur %d noeuds ; %d morceaux, souleves de %.1f mm au plus, le plus bas a %.2f mm de la tole" % (total, len(L), len(monte), max(monte or [0]), min(bas or [0]))


def tout(dossier):
    R = []
    for m in DC.MODELES:
        f = [os.path.join(dossier, "%s_LOD%d.gltf" % (m, q)) for q in (0, 1)]
        if all(map(os.path.exists, f)): R.append("etiquettes de %s au niveau 1 : %s" % (m, ajoute(*f)))
    return "\n".join(R) or "etiquettes : pas de fuselage"


if __name__ == "__main__": print(tout(sys.argv[1]))
