# -*- coding: utf-8 -*-
"""Zone de clic dans la baie de l'issue de secours.
Ouverte, l'issue est posee dans la cabine, comme sur le vrai avion : de dehors, plus rien a cliquer pour la remettre en place (vu dans le jeu le 24/12/2026).
Un voile invisible, sans volume de collision, suit la peau 3 cm dessous : fermee, le panneau le cache ; ouverte, il recoit le clic. Meme matiere invisible que les volumes de collision, sans leur etiquette.
Sans effet si c'est deja fait.   python baie_issue.py <dossier des modeles>"""
import glob, json, os, sys
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gltf_np import Modele

NOM = "ISSUE_BAIE_MESH"
MATIERE = {"alphaMode": "OPAQUE", "doubleSided": False, "emissiveFactor": [0, 0, 0], "extensions": {"ASOBO_material_invisible": {"enabled": True}}, "extras": {}, "name": "TBM960_ZONE_DE_CLIC",
           "pbrMetallicRoughness": {"baseColorFactor": [1, 1, 1, 1], "metallicFactor": 1, "roughnessFactor": 1}}
PROFIL = [(-.633, .185), (-.630, .260), (-.622, .340), (-.608, .440), (-.590, .530), (-.566, .600), (-.530, .670), (-.480, .735)]      # (x, y), 3 cm sous la peau relevee sur ISSUE_MESH
Z = (-4.855, -4.415)


def voile():
    P = np.array([(x, y, z) for x, y in PROFIL for z in Z], float); F = []
    for i in range(len(PROFIL) - 1): a = 2 * i; F += [(a, a + 1, a + 3), (a, a + 3, a + 2)]
    F = np.array(F); n = np.cross(P[F[0, 1]] - P[F[0, 0]], P[F[0, 2]] - P[F[0, 0]])
    if n[0] > 0: F = F[:, ::-1]                                                     # premiere face vers l'exterieur (x negatif : cote droit)
    T = np.zeros_like(P)
    for f in F: c = np.cross(P[f[1]] - P[f[0]], P[f[2]] - P[f[0]]); T[f] += c
    T /= np.linalg.norm(T, axis=1, keepdims=True); m = len(P)
    return np.r_[P, P].astype("<f4"), np.r_[T, -T].astype("<f4"), np.r_[P[:, [2, 1]], P[:, [2, 1]]].astype("<f4"), np.r_[F, F[:, ::-1] + m].astype("<u2")      # deux faces : on peut aussi cliquer de la cabine


def ajoute(f):
    m = Modele(f); j = m.j; noms = [n["name"] for n in m.N]
    if NOM in noms or "ISSUE_MESH" not in noms: return False
    r = j["scenes"][0]["nodes"]; assert len(r) == 1 and noms[r[0]] == "TBM960_FUSELAGE" and not {"translation", "rotation", "scale", "matrix"} & set(m.N[r[0]]), f
    b = bytearray(m.b); P, T, U, F = voile()

    def pose(x, cible, genre, bornes=False):
        while len(b) % 4: b.append(0)
        x = np.ascontiguousarray(x); j["bufferViews"].append({"buffer": 0, "byteLength": x.nbytes, "byteOffset": len(b), "target": cible}); b.extend(x.tobytes()); a = {"bufferView": len(j["bufferViews"]) - 1, "componentType": 5126 if x.dtype == np.dtype("<f4") else 5123, "count": len(x), "type": genre}
        if bornes: a["min"], a["max"] = [float(v) for v in x.min(0)], [float(v) for v in x.max(0)]
        j["accessors"].append(a); return len(j["accessors"]) - 1
    ma = next((i for i, x in enumerate(j["materials"]) if x["name"] == MATIERE["name"]), None)
    if ma is None: j["materials"].append(json.loads(json.dumps(MATIERE))); ma = len(j["materials"]) - 1
    for x in ("ASOBO_unique_id", "ASOBO_material_invisible"):
        if x not in j["extensionsUsed"]: j["extensionsUsed"].append(x)
    j["meshes"].append({"name": NOM, "primitives": [{"attributes": {"POSITION": pose(P, 34962, "VEC3", True), "NORMAL": pose(T, 34962, "VEC3"), "TEXCOORD_0": pose(U, 34962, "VEC2")}, "indices": pose(F.ravel(), 34963, "SCALAR"), "material": ma}]})
    m.N.append({"extensions": {"ASOBO_unique_id": {"id": NOM}}, "mesh": len(j["meshes"]) - 1, "name": NOM}); m.N[r[0]].setdefault("children", []).append(len(m.N) - 1)
    while len(b) % 4: b.append(0)
    j["buffers"][0]["byteLength"] = len(b); q = os.path.join(os.path.dirname(f), j["buffers"][0]["uri"])
    for g, x in ((q, bytes(b)), (f, json.dumps(j, ensure_ascii=False, separators=(",", ":")).encode("utf-8"))): open(g + ".neuf", "wb").write(x); os.replace(g + ".neuf", g)
    return True


def tout(dossier): return ["zone de clic posee dans la baie de l'issue de secours : " + os.path.basename(f) for f in sorted(glob.glob(os.path.join(dossier, "TBM960_FUSELAGE_LOD[0-9].gltf"))) if ajoute(f)]


if __name__ == "__main__":
    for l in tout(sys.argv[1]): print(l)
