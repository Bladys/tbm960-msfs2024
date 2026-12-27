# -*- coding: utf-8 -*-
"""Controle independant des glTF exportes (numpy seul) : noeuds, identifiants, peaux, animation, cotes.
python verifier_export.py <dossier model>"""
import sys, os, json, math
import numpy as np

IN = .0254; TYPES = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}; NB = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4, MAT4=16)


class G:
    def __init__(s, p):
        s.j = json.load(open(p, encoding="utf-8")); s.b = [open(os.path.join(os.path.dirname(p), b["uri"]), "rb").read() for b in s.j["buffers"]]
        s.N = s.j["nodes"]; s.par = {c: i for i, n in enumerate(s.N) for c in n.get("children", [])}; s.id = {n["name"]: i for i, n in enumerate(s.N)}

    def acc(s, i):
        a = s.j["accessors"][i]; v = s.j["bufferViews"][a["bufferView"]]; t = TYPES[a["componentType"]]; n = NB[a["type"]]; o = v.get("byteOffset", 0) + a.get("byteOffset", 0); pas = v.get("byteStride")
        if pas and pas != n * np.dtype(t).itemsize:
            r = np.frombuffer(s.b[v["buffer"]], np.uint8, pas * a["count"], o).reshape(a["count"], pas)[:, :n * np.dtype(t).itemsize].copy().view(t).reshape(a["count"], n)
        else:
            r = np.frombuffer(s.b[v["buffer"]], t, n * a["count"], o).reshape(a["count"], n)
        return r / np.iinfo(t).max if a.get("normalized") else r

    def pose(s, t=None):
        L = []
        for n in s.N:
            L.append([np.array(n.get("translation", (0, 0, 0)), float), np.array(n.get("rotation", (0, 0, 0, 1)), float), np.array(n.get("scale", (1, 1, 1)), float)])
        if t is not None:
            for a in s.j.get("animations", []):
                for c in a["channels"]:
                    e = a["samplers"][c["sampler"]]; T, V = s.acc(e["input"])[:, 0], s.acc(e["output"]); i = min(max(int(np.searchsorted(T, t, "right")) - 1, 0), len(T) - 1); k = min(i + 1, len(T) - 1)
                    f = 0 if k == i else np.clip((t - T[i]) / (T[k] - T[i]), 0, 1); a0, a1 = V[i].astype(float), V[k].astype(float)
                    if c["target"]["path"] == "rotation" and a0 @ a1 < 0:
                        a1 = -a1
                    v = a0 * (1 - f) + a1 * f; q = {"translation": 0, "rotation": 1, "scale": 2}[c["target"]["path"]]; L[c["target"]["node"]][q] = v / np.linalg.norm(v) if q == 1 else v
        M = {}

        def monde(i):
            if i not in M:
                t_, (x, y, z, w), e = L[i]; R = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])
                m = np.eye(4); m[:3, :3] = R * e; m[:3, 3] = t_; M[i] = monde(s.par[i]) @ m if i in s.par else m
            return M[i]
        return [monde(i) for i in range(len(s.N))]

    def sommets(s, nom, t=None):
        """Sommets (repere glTF : y haut, z avant), indices, UV. Convention MSFS : les sommets d'un maillage a squelette sont
        ranges dans le repere local de leur noeud, alors que la norme glTF les veut dans le repere du monde."""
        M = s.pose(t); M0 = s.pose(); i = s.id[nom]; n = s.N[i]; out = []; o = 0; idx = []; uv = []
        for p in s.j["meshes"][n["mesh"]]["primitives"]:
            v = s.acc(p["attributes"]["POSITION"]).astype(float); v = np.c_[v, np.ones(len(v))]
            if "skin" in n:
                v = v @ M0[i].T; k = s.j["skins"][n["skin"]]; B = s.acc(k["inverseBindMatrices"]).reshape(-1, 4, 4).transpose(0, 2, 1).astype(float); J = np.array([M[j] @ B[q] for q, j in enumerate(k["joints"])])
                w, jt = s.acc(p["attributes"]["WEIGHTS_0"]).astype(float), s.acc(p["attributes"]["JOINTS_0"]).astype(int); v = sum(w[:, q:q + 1] * np.einsum("nij,nj->ni", J[jt[:, q]], v) for q in range(4))
            else:
                v = v @ M[i].T
            out.append(v[:, :3]); idx.append(s.acc(p["indices"])[:, 0].astype(int) + o); uv.append(s.acc(p["attributes"]["TEXCOORD_0"])); o += len(v)
        return np.vstack(out), np.concatenate(idx).reshape(-1, 3), np.vstack(uv)


def calage(g, nom, t):
    """Angle de la corde a la station 30 in sur la pale du haut, mesure sur les sommets."""
    v, ix, uv = g.sommets(nom, t)
    # coupe exacte par le plan y = 30 in
    T = v[ix]; T = T[(np.abs(T[:, :, 0]) < 15 * IN).all(1)]; h = T[:, :, 1] - 30 * IN; T = T[(h.min(1) < 0) & (h.max(1) > 0)]; P = []
    for t_ in T:
        for a in range(3):
            p, q = t_[a], t_[(a + 1) % 3]; u, w = p[1] - 30 * IN, q[1] - 30 * IN
            if u * w < 0:
                P.append(p + (q - p) * u / (u - w))
    P = np.array(P)[:, [0, 2]]; d = np.hypot(*(P[:, None] - P[None]).transpose(2, 0, 1)); i, j = np.unravel_index(d.argmax(), d.shape); c = P[i] - P[j]
    return math.degrees(math.atan2(c[1], c[0])), d.max() / IN


ok = True


def dit(c, txt):
    global ok
    ok &= bool(c); print("   %s %s" % ("OK " if c else "ECHEC", txt))


if __name__ == "__main__":
    D = sys.argv[1]; ref = None
    for f in sorted(x for x in os.listdir(D) if x.startswith("TBM960_HELICE") and x.endswith(".gltf")):
        g = G(os.path.join(D, f)); print(f); noms = [n["name"] for n in g.N]
        ids = [n.get("extensions", {}).get("ASOBO_unique_id", {}).get("id") for n in g.N]; dit(len(set(ids)) == len(ids) and None not in ids and ids == noms, "%d noeuds, identifiants uniques et egaux aux noms" % len(ids))
        if "INTERNE" not in f:
            ref = ref or sorted(noms); dit(sorted(noms) == ref if "LOD4" not in f else set(noms) < set(ref), "memes noeuds que LOD0" if "LOD4" not in f else "noeuds repris de LOD0, un seul maillage par version")
        A = g.j.get("animations", []); dit(len(A) == 1 and A[0]["name"] == "PROPELLER_PITCH", "animation unique %s, %d canaux" % ([a["name"] for a in A], len(A[0]["channels"]) if A else 0))
        T = [float(g.acc(e["input"])[-1, 0]) for a in A for e in a["samplers"]]; dit(abs(max(T) - 12) < 1e-3 and abs(min(T) - 12) < 1e-3, "duree %.2f s = 360 images a 30/s" % max(T))
        for m in g.j["materials"]:
            t = [g.j["images"][g.j["textures"][i]["source"]]["uri"] for i in (m["pbrMetallicRoughness"]["baseColorTexture"]["index"], m["occlusionTexture"]["index"], m["normalTexture"]["index"])]
            sans = "noCastShadow" in json.dumps(m) and '"noCastShadow": true' in json.dumps(m); g_ = m.get("extras", {}).get("ASOBO_material_code", "Standard")
            dit(all(os.path.exists(os.path.join(D, u)) for u in t), "materiau %s (%s) : %s" % (m["name"], g_, ", ".join(os.path.basename(u) for u in t)))
            dit(sans == (m["name"] == "TBM960_HELICE_ROTATION"), "        ombre portee : %s" % ("non" if sans else "oui"))
        for n in g.N:
            if "mesh" in n:
                v, ix, uv = g.sommets(n["name"]); r = np.hypot(v[:, 0], v[:, 1]).max() / IN; pr = g.j["meshes"][n["mesh"]]["primitives"]
                print("       %-20s %6d triangles %6d sommets  R max %6.2f in  avant %6.2f  arriere %6.2f  materiaux %d" % (n["name"], len(ix), len(v), r, v[:, 2].max() / IN, v[:, 2].min() / IN, len(pr)))
                if n["name"] == "PROP_DETAIL_MESH" or n["name"] == "PROP_ROTATION_MESH":
                    r = max(np.hypot(*g.sommets(n["name"], (90 - b) / 30)[0][:, :2].T).max() / IN for b in (30, 19.5, 12.5, 0, -9.3))
                    dit(45.4 < r < 45.52, "diametre balaye %.2f in (91 attendu)" % (2 * r))
                    for b in (86.1, 38.4, 19.5, -9.3):
                        a, c = calage(g, n["name"], (90 - b) / 30); a = (a + 90) % 180 - 90; a = -a if abs(-a - b) < abs(a - b) else a
                        dit(min(abs(a - b), abs(abs(a - b) - 180)) < 1.0, "image %5.1f : corde a 30 in = %6.2f deg pour un calage de %5.1f (corde %.2f in)" % (90 - b, a, b, c))
        if "CONE_OMBRE" in g.id:
            dit(g.N[g.par[g.id["CONE_OMBRE"]]]["name"] == "PROP_ROTATION" and g.N[g.par[g.id["CONE_HELICE"]]]["name"] == "PROP_DETAIL", "cone separe sous PROP_DETAIL, cone d'ombre sous PROP_ROTATION")
            dit(len(g.j["meshes"][g.N[g.id["PROP_ROTATION_MESH"]]["mesh"]]["primitives"]) == 1, "version haute vitesse : un seul maillage, un seul materiau")
        for n in ("PROP_DETAIL", "PROP_ROTATION", "PROP_INTERNE"):
            if n in g.id:
                M = g.pose()[g.id[n]]; dit(np.allclose(M[:3, 2], (0, 0, 1), atol=1e-5) and np.allclose(M[:3, 3], 0, atol=1e-6), "%s : pivot au centre, axe Z du noeud glTF vers l'avant (sens horaire)" % n)
    print("RESULTAT :", "tout est conforme" if ok else "au moins un controle a echoue")
