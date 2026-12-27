# -*- coding: utf-8 -*-
"""Remet au propre les coordonnees de texture des vitres et des lampes, dans les modeles exportes.
Elles etaient en pouces, avec un decalage de 2000 a 4000 par face : le compilateur les range en demi-precision, qui n'a plus que 2 a 4 unites de finesse a cette taille.
Chaque morceau est ramene pres de 0, a la meme echelle partout : 1 = 40 pouces, environ 1 m. Sans effet sur les matieres a texture et sur un modele deja traite.
python verres_uv.py <dossier des modeles> [verifier]"""
import json, os, struct, sys
import numpy as np

ECH = 1 / 40.0; LIMITE = 8.0; UNIES = ("TBM960_HUBLOTS",)      # HUBLOTS : une image d'une seule teinte


def morceaux(q, tri):
    """numero de morceau de chaque sommet : triangles relies par leurs sommets, puis morceaux proches de moins de 200 unites reunis (une face entiere garde ses proportions)"""
    p = np.arange(len(q))
    def r(i):
        while p[i] != i: p[i] = p[p[i]]; i = p[i]
        return i
    for a, b, c in tri:
        a, b, c = r(a), r(b), r(c); p[b] = a; p[c] = a
    g = np.array([r(i) for i in range(len(q))]); C = {}
    for k in np.unique(g):
        z = q[g == k].min(0); cle = tuple(np.floor(z / 200.0).astype(int)); C.setdefault(cle, []).append(k)
    s = np.zeros(len(q), int)
    for n, l in enumerate(C.values()): s[np.isin(g, l)] = n
    return s


def traite(f, ecrit):
    j = json.load(open(f, encoding="utf-8")); d = os.path.dirname(f); B = [bytearray(open(os.path.join(d, b["uri"]), "rb").read()) for b in j["buffers"]]; n = 0; vus = {}; touche = set(); reste = 0.0
    def acc(i):
        a = j["accessors"][i]; bv = j["bufferViews"][a["bufferView"]]; return a, bv, bv.get("byteOffset", 0) + a.get("byteOffset", 0)
    for me in j["meshes"]:
        for pr in me["primitives"]:
            m = j["materials"][pr["material"]] if "material" in pr else {}; nom = m.get("name", "")
            if "ASOBO_material_invisible" in m.get("extensions", {}) or (m.get("pbrMetallicRoughness", {}).get("baseColorTexture") and not nom.startswith(UNIES)) or "TEXCOORD_0" not in pr["attributes"]: continue
            i = pr["attributes"]["TEXCOORD_0"]; a, bv, o = acc(i); assert a["componentType"] == 5126 and not bv.get("byteStride") and vus.setdefault(i, nom) == nom, (f, me.get("name"))
            q = np.frombuffer(bytes(B[bv["buffer"]][o:o + 8 * a["count"]]), "<f4").reshape(-1, 2).astype(float)
            if np.abs(q).max() > LIMITE:
                if ecrit:
                    ai, bi, oi = acc(pr["indices"]); I = np.frombuffer(bytes(B[bi["buffer"]][oi:oi + {5121: 1, 5123: 2, 5125: 4}[ai["componentType"]] * ai["count"]]), {5121: "<u1", 5123: "<u2", 5125: "<u4"}[ai["componentType"]]).astype(int).reshape(-1, 3); s = morceaux(q, I)
                    for k in np.unique(s): z = s == k; q[z] = (q[z] - q[z].min(0)) * ECH
                    B[bv["buffer"]][o:o + 8 * a["count"]] = q.astype("<f4").tobytes(); touche.add(bv["buffer"]); n += 1
                    for c, h in (("min", q.min(0)), ("max", q.max(0))):
                        if c in a: a[c] = [float(x) for x in h.astype("<f4")]
                reste = max(reste, np.abs(q).max())
    if touche:
        for k in touche: p = os.path.join(d, j["buffers"][k]["uri"]); open(p + ".neuf", "wb").write(B[k]); os.replace(p + ".neuf", p)
        if any("min" in j["accessors"][i] for i in vus): open(f + ".neuf", "w", encoding="utf-8", newline="\n").write(json.dumps(j, ensure_ascii=False, separators=(",", ":"))); os.replace(f + ".neuf", f)
    return n, reste


if __name__ == "__main__":
    D, ecrit = sys.argv[1], len(sys.argv) < 3; N = 0; R = 0.0; F = sorted(x for x in os.listdir(D) if x.endswith(".gltf"))
    for x in F: n, r = traite(os.path.join(D, x), ecrit); N += n; R = max(R, r)
    print("%d modeles, %d vitres et lampes remises au propre ; plus grande coordonnee : %.2f" % (len(F), N, R)); sys.exit(0 if R <= LIMITE else 1)
