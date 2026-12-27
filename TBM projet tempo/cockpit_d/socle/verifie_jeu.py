# -*- coding: utf-8 -*-
"""verifie_jeu.py [dossier] : integrite des glTF exportes (Python de l'atelier) : tailles, bornes, indices, normales, UV, triangles nuls, noms, identifiants, animations, cartes citees, taille du dernier niveau."""
import glob, json, os, re, sys
import numpy as np
D = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "jeu"); CT = {5121: np.uint8, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}; NC = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}; ECHEC = 0; B = {}


def dit(ok, t):
    global ECHEC
    ECHEC += not ok; print("  ", "ok   " if ok else "ECHEC", t)


for f in sorted(glob.glob(os.path.join(D, "model", "*.gltf"))):
    j = json.load(open(f, encoding="utf-8")); b = open(os.path.join(os.path.dirname(f), j["buffers"][0]["uri"]), "rb").read(); P = []; A = []
    for i, a in enumerate(j["accessors"]):
        v = j["bufferViews"][a["bufferView"]]; n = a["count"] * NC[a["type"]]; x = np.frombuffer(b, CT[a["componentType"]], n, v["byteOffset"]); A.append(x.reshape(-1, NC[a["type"]]) if NC[a["type"]] > 1 else x)
        if v["byteOffset"] % 4 or x.nbytes != v["byteLength"]: P.append("accesseur %d" % i)
    if len(b) != j["buffers"][0]["byteLength"]: P.append("taille du .bin")
    nt = ns = nuls = 0; uvh = []; nm = 0; gros = []; T = {}; N = j["nodes"]; pere = {c: i for i, n in enumerate(N) for c in n.get("children", [])}

    def monde(i):
        t = np.zeros(3)
        while i is not None: t = t + np.array(N[i].get("translation", (0, 0, 0))); i = pere.get(i)
        return t
    lo, hi = np.full(3, 1e9), np.full(3, -1e9)
    for i, n in enumerate(N):
        if "mesh" not in n: continue
        for p in j["meshes"][n["mesh"]]["primitives"]:
            q = p["attributes"]; V, NN, U, I = A[q["POSITION"]], A[q["NORMAL"]], A[q["TEXCOORD_0"]], A[p["indices"]].astype(int); a = j["accessors"][q["POSITION"]]; nt += len(I) // 3; ns += len(V)
            if len(I) % 3 or I.max() >= len(V) or not (len(V) == len(NN) == len(U)): P.append("indices de " + n["name"])
            if not np.allclose(a["min"], V.min(0), atol=1e-6) or not np.allclose(a["max"], V.max(0), atol=1e-6): P.append("bornes de " + n["name"])
            if not all(np.isfinite(x).all() for x in (V, NN, U)): P.append("valeur non finie : " + n["name"])
            nm = max(nm, float(np.abs(np.linalg.norm(NN, axis=1) - 1).max())); X = V[I.reshape(-1, 3)].astype(float); g = np.cross(X[:, 1] - X[:, 0], X[:, 2] - X[:, 0]); nuls += int((np.linalg.norm(g, axis=1) < 1e-13).sum()); nn = NN[I.reshape(-1, 3)].mean(1); env = float(((g * nn).sum(1) < 0).mean()); m = j["materials"][p["material"]]["name"]
            if env > .02: gros.append((n["name"], m, round(env, 3)))
            if U.min() < -1e-4 or U.max() > 1.0001: uvh.append(n["name"])
            if m not in ("CKP_COLLISION", "CKP_OCCULTEUR"): w = monde(i); lo, hi = np.minimum(lo, V.min(0) + w), np.maximum(hi, V.max(0) + w)
    noms = [n["name"] for n in N]; u = [n.get("extensions", {}).get("ASOBO_unique_id", {}).get("id") for n in N]; an = [a["name"] for a in j.get("animations", [])]
    if len(set(noms)) != len(noms): P.append("noms en double")
    if u != noms: P.append("identifiants uniques")
    if [n for n in noms if re.search(r"[^A-Za-z0-9_]", n)]: P.append("caractere interdit dans un nom")
    if len(set(an)) != len(an): P.append("animations en double")
    for a in j.get("animations", []):
        for s in a["samplers"]:
            t = A[s["input"]]
            if (np.diff(t) <= 0).any() or t[0] != 0 or len(t) != len(A[s["output"]]): P.append("temps de " + a["name"])
        for c in a["channels"]:
            if c["target"]["path"] == "rotation" and abs(np.linalg.norm(A[a["samplers"][c["sampler"]]["output"]], axis=1) - 1).max() > 1e-5: P.append("quaternion de " + a["name"])
    ext = set(re.findall(r'"((?:ASOBO|KHR|MSFT)_\w+)"\s*:', json.dumps({k: v for k, v in j.items() if k != "extensionsUsed"}))); m = ext - set(j["extensionsUsed"])
    if m: P.append("extensions non declarees %s" % m)
    ab = [i["uri"] for i in j.get("images", []) if not os.path.exists(os.path.join(os.path.dirname(f), i["uri"]))]; B[os.path.basename(f)] = (lo, hi); dit(not P, "%-26s %4d noeuds %7d triangles %7d sommets %2d matieres %3d animations %s" % (os.path.basename(f), len(N), nt, ns, len(j.get("materials", [])), len(an), sorted(set(P))[:6] or "")); dit(nm < 1e-3, "   normales unitaires a %.0e pres" % nm); dit(not nuls, "   %d triangles nuls" % nuls); dit(not gros, "   normales opposees a la face : %s" % (gros[:6] or "aucune")); dit(not uvh, "   textures hors du carre 0..1 : %s" % (uvh[:6] or "aucune")); dit(not ab, "   cartes citees absentes : %s" % (ab or "aucune"))
k = sorted(B)
if len(k) > 1: t = {x: float(np.linalg.norm(B[x][1] - B[x][0])) for x in k}; dit(t[k[-1]] >= .9 * t[k[0]], "dernier niveau a la taille entiere : %.2f m contre %.2f m" % (t[k[-1]], t[k[0]]))


def tourne(a, d):
    a = np.asarray(a, float) / np.linalg.norm(a); t = np.radians(d); K = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]]); return np.eye(3) + np.sin(t) * K + (1 - np.cos(t)) * K @ K


def quat(q): x, y, z, w = q; return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])


def mouvements():
    """Chaque position de mouvements.json, rejouee dans le glTF : l'ecart entre le point attendu (axe et pivot de la zone) et le point obtenu (noeud, piste, pour-cent)."""
    f = os.path.join(D, "model", "TBM960_COCKPIT_LOD0.gltf"); t = os.path.join(D, "animations.json"); z = os.path.join(os.path.dirname(os.path.dirname(D)), "zones")
    if not (os.path.exists(f) and os.path.exists(t)): return
    j = json.load(open(f, encoding="utf-8")); b = open(f[:-5] + ".bin", "rb").read(); N = j["nodes"]; nom = {n["name"]: i for i, n in enumerate(N)}; pere = {c: i for i, n in enumerate(N) for c in n.get("children", [])}; AN = {a["name"]: a for a in j["animations"]}; tab = json.load(open(t, encoding="utf-8")); M = []

    def lit(i): a = j["accessors"][i]; v = j["bufferViews"][a["bufferView"]]; k = NC[a["type"]]; return np.frombuffer(b, CT[a["componentType"]], a["count"] * k, v["byteOffset"]).reshape(-1, k).astype(float)
    if os.path.exists(os.path.join(D, "mouvements.json")): M = json.load(open(os.path.join(D, "mouvements.json"), encoding="utf-8"))      # ceux de l'export
    for d in sorted(os.listdir(z)) if not M and os.path.isdir(z) else []:
        g = os.path.join(z, d, "sortie", "mouvements.json")
        if os.path.exists(g): M += json.load(open(g, encoding="utf-8"))
    pire, n, vu, mal = 0.0, 0, {}, []
    for m in M:
        k = m["noeud"]
        if k not in nom: continue
        L = [a for a, x in tab.items() if x["noeud"] == k and x["genre"] == m["genre"]]; r = vu.setdefault((k, m["genre"]), 0); vu[(k, m["genre"])] += 1
        if r >= len(L): mal.append("%s : mouvement %d sans animation" % (k, r + 1)); continue
        x = tab[L[r]]; a = AN[L[r]]; c = a["channels"][0]; s = a["samplers"][0]; T, V = lit(s["input"]).ravel(), lit(s["output"]); i = nom[k]; pr = j["meshes"][N[i]["mesh"]]["primitives"][0] if "mesh" in N[i] else None
        if pr is None: continue
        P0 = lit(pr["attributes"]["POSITION"])[:40]; cible = c["target"]["node"]
        for p, v in m["positions"].items():
            if p not in x["pour_cent"]: mal.append("%s : position %s absente de l'export" % (k, p)); continue
            tps = np.clip(x["pour_cent"][p], 0, 100) / 100 * T[-1]; q = np.array([np.interp(tps, T, V[:, h]) for h in range(V.shape[1])]); P = P0; e = i
            while e is not None:
                R, t0 = np.eye(3), np.array(N[e].get("translation", (0, 0, 0)), float)
                if e == cible and c["target"]["path"] == "rotation": R = quat(q / np.linalg.norm(q))
                elif e == cible: t0 = q
                P = P @ R.T + t0; e = pere.get(e)
            Q = P0; e = i
            while e is not None: Q = Q + np.array(N[e].get("translation", (0, 0, 0)), float); e = pere.get(e)
            v = float(v); o = np.array(m["pivot"], float) * .0254; w = (Q - o) @ tourne(m["axe"], v).T + o if m["genre"] == "rotation" else Q + np.asarray(m["axe"], float) / np.linalg.norm(m["axe"]) * v * .001; ec = float(np.linalg.norm(w - P, axis=1).max()) * 1000; n += 1; pire = max(pire, ec)
            if ec > .25: mal.append("%s %s : %.2f mm" % (k, p, ec))
    dit(not mal and n > 0, "%d positions rejouees dans le glTF, ecart au plus %.3f mm %s" % (n, pire, mal[:12] or ""))


mouvements()
print("%d echec(s)" % ECHEC)
