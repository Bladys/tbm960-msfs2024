"""Compare l'helice d'origine et l'helice corrigee, sommet par sommet. Usage : python comparer_helice.py <model origine> <model corrige>
Pose calculee comme le simulateur : matrices inverses du fichier ignorees, pose de repos prise dans les noeuds, sommets dans le repere du maillage.
Le fichier corrige est aussi relu selon la norme glTF (matrices inverses du fichier) : les deux lectures doivent donner la meme forme."""
import json, os, sys
import numpy as np

CT = {5121: "u1", 5123: "<u2", 5125: "<u4", 5126: "<f4"}; NC = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}


def q2m(q):
    x, y, z, w = np.array(q, float) / np.linalg.norm(q)
    return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])


class Modele:
    def __init__(s, d, nom):
        s.g = json.load(open(os.path.join(d, nom + ".gltf"), encoding="utf-8")); s.b = open(os.path.join(d, s.g["buffers"][0]["uri"]), "rb").read()
        s.N = s.g["nodes"]; s.P = {c: i for i, n in enumerate(s.N) for c in n.get("children", [])}; s.id = {n["name"]: i for i, n in enumerate(s.N)}

    def acc(s, i):
        a = s.g["accessors"][i]; v = s.g["bufferViews"][a["bufferView"]]; k = NC[a["type"]]
        return np.frombuffer(s.b, CT[a["componentType"]], a["count"] * k, v.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(-1, k)

    def poses(s, image=None):
        trs = [dict(translation=n.get("translation", [0, 0, 0]), rotation=n.get("rotation", [0, 0, 0, 1]), scale=n.get("scale", [1, 1, 1])) for n in s.N]
        if image is not None:
            for a in s.g["animations"]:
                for c in a["channels"]:
                    x = a["samplers"][c["sampler"]]; trs[c["target"]["node"]][c["target"]["path"]] = s.acc(x["output"])[image]
        L = []
        for t in trs:
            m = np.eye(4); m[:3, :3] = q2m(t["rotation"]) * np.array(t["scale"], float); m[:3, 3] = t["translation"]; L.append(m)
        G = lambda i: G(s.P[i]) @ L[i] if i in s.P else L[i]
        return [G(i) for i in range(len(L))]

    def sommets(s, noeud, image, norme=False):
        n = s.N[s.id[noeud]]; p, = s.g["meshes"][n["mesh"]]["primitives"]; V = s.acc(p["attributes"]["POSITION"]).astype(float); Q = s.acc(p["attributes"]["NORMAL"]).astype(float)
        R, G = s.poses(), s.poses(image); H = np.c_[V, np.ones(len(V))]; M0 = R[s.id[noeud]]
        if "skin" not in n:
            M = G[s.id[noeud]]; return H @ M[:3].T, Q @ M[:3, :3].T
        k = s.g["skins"][n["skin"]]; J = s.acc(p["attributes"]["JOINTS_0"]); W = s.acc(p["attributes"]["WEIGHTS_0"]).astype(float); I = s.acc(k["inverseBindMatrices"]).reshape(-1, 4, 4).transpose(0, 2, 1)
        K = np.stack([G[j] @ (I[i] if norme else np.linalg.inv(R[j]) @ M0) for i, j in enumerate(k["joints"])]); T = np.einsum("nk,nkab->nab", W, K[J])
        return np.einsum("nab,nb->na", T, H)[:, :3], np.einsum("nab,nb->na", T[:, :3, :3], Q)


if __name__ == "__main__":
    pire = 0
    for q in range(5):
        a, b = (Modele(d, "TBM960_HELICE_LOD%d" % q) for d in sys.argv[1:3]); mx = nx = kx = 0
        assert [n["name"] for n in a.N] == [n["name"] for n in b.N] and a.g["materials"] == b.g["materials"] and a.g["images"] == b.g["images"] and a.g["animations"] == b.g["animations"]
        for n in [n["name"] for n in a.N if "mesh" in n]:
            for im in (0, 4, 52, 70, 99, 180, 300, 360):
                (va, na), (vb, nb), (vk, nk) = a.sommets(n, im), b.sommets(n, im), b.sommets(n, im, True)
                mx = max(mx, abs(va - vb).max()); nx = max(nx, abs(na - nb).max()); kx = max(kx, abs(vb - vk).max(), abs(nb - nk).max())
        R = b.poses(); ax = {n: R[b.id[n]][:3, 2].round(6).tolist() for n in ("PROP_DETAIL", "PROP_ROTATION", "PROP_DETAIL_MESH", "PROP_ROTATION_MESH", "CONE_HELICE", "CONE_OMBRE") if n in b.id}
        for i, c in enumerate(b.g["accessors"]):
            if "min" in c and c["type"] == "VEC3":
                x = b.acc(i); assert np.array_equal(np.array(c["min"], "f4"), x.min(0)) and np.array_equal(np.array(c["max"], "f4"), x.max(0))
        print("LOD%d ecart position %.1e m, normales %.1e, lecture norme glTF %.1e | axe Z :" % (q, mx, nx, kx), ax); pire = max(pire, mx, nx, kx)
    print("RESULTAT :", "conforme" if pire < 2e-6 else "ECART", "%.1e" % pire)
