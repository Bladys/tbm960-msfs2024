# marque.py : une seule fois, met l'empreinte neuve (sans le volume arriere) dans assemblage/lumiere/coque.json si l'ancienne va encore a la forme livree ; essaie aussi le redressement du dernier niveau
import sys, os, json, hashlib, numpy as np; S = r"H:\TBM 980\TBM 960\TBM projet tempo\cockpit_d\socle"; sys.path[:0] = [S]
import bpy, assemble as AS, atelier as A, ensemble as EN, jeu as J, cuire as CU
A.vide() if hasattr(A, "vide") else None
Z, _ = AS.reunit(["coque"]); O = Z["coque"]
neuf = EN.empreinte(O); f0 = EN.arriere; EN.arriere = lambda o: np.zeros(len(o.data.polygons), bool); vieux = EN.empreinte(O); EN.arriere = f0
av = J.sans_arriere(O); apres = EN.empreinte(O); print("empreinte pareille avant et apres le retrait :", neuf == apres, "faces", sum(int(f0(m[0]).sum()) for m in av))
for o, me in av: o.data = me
f = os.path.join(EN.SORT, "coque.json"); j = json.load(open(f, encoding="utf-8")); print("la carte va a la forme livree :", j["uv"] == vieux)
if j["uv"] == vieux and neuf == apres: j["uv"] = neuf; json.dump(j, open(f + ".neuf", "w", encoding="utf-8")); os.replace(f + ".neuf", f); print("empreinte mise a jour")

F = os.path.join(S, "jeu", "model", "TBM960_COCKPIT_LOD4.gltf"); g = json.load(open(F, encoding="utf-8")); B = open(F[:-5] + ".bin", "rb").read(); CT = {5126: np.float32, 5123: np.uint16, 5125: np.uint32, 5122: np.int16, 5120: np.int8, 5121: np.uint8}; NC = dict(VEC3=3, VEC2=2, SCALAR=1, VEC4=4)
def lit(i): a = g["accessors"][i]; v = g["bufferViews"][a["bufferView"]]; k = NC[a["type"]]; return np.frombuffer(B, CT[a["componentType"]], a["count"] * k, v["byteOffset"] + a.get("byteOffset", 0)).reshape(-1, k)
for m in g["meshes"]:
    for p in m["primitives"]:
        P, N, T = lit(p["attributes"]["POSITION"]).astype(float), lit(p["attributes"]["NORMAL"]).astype(float)[:, :3], lit(p["indices"]).astype(int).reshape(-1, 3); N /= np.linalg.norm(N, axis=1)[:, None]
        op = lambda P, N, T: float(((np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]) * N[T].mean(1)).sum(1) < 0).mean())
        P2, N2, U2, T2 = J.face_au_jour(P, N, np.zeros((len(P), 2)), T, 900); print("dernier niveau : %d sommets, %.3f retournees -> %d sommets, %.3f" % (len(P), op(P, N, T), len(P2), op(P2, N2, T2)))
