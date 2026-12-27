# -*- coding: utf-8 -*-
"""Ajoute les volumes de collision de volumes.py dans une COPIE d'un modele glTF source, sans rien changer d'autre.

  ajoute_collisions(entree.gltf, sortie.gltf, modele)   -> bilan (dictionnaire) ; le controle avant / apres est fait a chaque appel
  ajoute_affichage(entree.xml, sortie.xml, modele, noms) -> copie du XML avec une condition d'affichage par volume (chariot du groupe de parc, portes du capot moteur)

Encodage, identique a celui des exportateurs Asobo (Blender : asobo_tags.py, asobo_material_invisible.py ; 3ds Max : FlightSimColliderExtension.cs) et a ROUE_COLLISION de TBM960_TRAIN_LOD0 :
un maillage simple dont la matiere porte ASOBO_material_invisible {enabled: true} et ASOBO_tags {tags: ["Collision"]}, sur un noeud enfant du noeud anime.
La documentation demande ces maillages a TOUS les niveaux de detail (page Airframe Collision Meshes, Envelope Collision Mesh).

  python ajoute.py entree.gltf sortie.gltf TBM960_CAPOT
  python ajoute.py --tout dossier_des_modeles dossier_de_sortie
"""
import copy, hashlib, json, os, re, sys, xml.dom.minidom
import numpy as np
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.dirname(os.path.dirname(os.path.abspath(__file__)))]
from gltf_np import Modele
import volumes as vol

MATIERE = {"alphaMode": "OPAQUE", "doubleSided": False, "emissiveFactor": [0, 0, 0], "extensions": {"ASOBO_material_invisible": {"enabled": True}, "ASOBO_tags": {"tags": ["Collision"]}}, "extras": {},
           "name": "TBM960_COLLISION", "pbrMetallicRoughness": {"baseColorFactor": [1, 1, 1, 1], "metallicFactor": 1, "roughnessFactor": 1}}
EXTENSIONS = ("ASOBO_unique_id", "ASOBO_material_invisible", "ASOBO_tags")
# Le chariot n'existe a l'ecran que s'il est appele : ses volumes doivent disparaitre avec lui. Les portes du capot moteur sont trop minces pour cacher leur volume a la souris :
# il n'existe que porte fermee (ouverte, elle est a 1,7 m du sol et plus haut). Le disque d'helice (facultatif) n'existe qu'au-dessus de 20 tr/min.
CONDITIONS = {"TBM960_GROUPE_PARC": {"*": "(L:1:TBM960_GPU_APPROCHE, number) 0 &gt;"}, "TBM960_HELICE": {"TBM960_COL_PROP_ROTATION": "(A:PROP RPM:1, rpm) 20 &gt;"},
              "TBM960_CAPOT": {"TBM960_COL_PORTE_G": "(L:1:TBM960_CAPOT_GAUCHE_POSITION) 0 &lt;=", "TBM960_COL_PORTE_D": "(L:1:TBM960_CAPOT_DROIT_POSITION) 0 &lt;="}}


def lire(f):
    t = open(f, encoding="utf-8", newline="").read(); return t, json.loads(t)


def ecrire(f, j, modele_texte):
    """Meme presentation que l'original : compacte ou indentee, memes fins de ligne."""
    fin = "\r\n" if "\r\n" in modele_texte[:400] else "\n"; m = re.match(r"\{\r?\n( +)", modele_texte)
    t = json.dumps(j, ensure_ascii=False, indent=len(m.group(1))) if m else json.dumps(j, ensure_ascii=False, separators=(",", ":"))
    with open(f, "w", encoding="utf-8", newline="") as s: s.write(t.replace("\n", fin) if m else t)


def attributs(V, F):
    """Normales moyennes par sommet et coordonnees de texture non nulles (metres, projection sur le plan de la normale)."""
    n = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); N = np.zeros_like(V)
    for k in range(3): np.add.at(N, F[:, k], n)
    l = np.linalg.norm(N, axis=1, keepdims=True); N = np.where(l > 1e-12, N / np.maximum(l, 1e-12), [0, 1, 0]); a = np.abs(N).argmax(1); r = np.arange(len(V))
    return N, np.c_[V[r, (a + 1) % 3], V[r, (a + 2) % 3]]


def ajoute_collisions(entree, sortie, modele=None, disque=False):
    entree, sortie = os.path.abspath(entree), os.path.abspath(sortie); assert os.path.normcase(entree) != os.path.normcase(sortie), "la sortie doit etre une copie"
    modele = modele or re.sub(r"_LOD\d+$", "", os.path.basename(entree)[:-5]); texte, j = lire(entree); avant = copy.deepcopy(j); m = Modele(entree); noms = [n["name"] for n in j["nodes"]]
    assert not any(n.startswith("TBM960_COL_") for n in noms), "volumes deja presents dans " + entree
    L = vol.volumes(modele, noms, disque); anims = {a["name"] for a in j.get("animations", [])}; donnees = bytearray(m.b); assert len(donnees) == j["buffers"][0]["byteLength"]

    def pose(x, cible, genre):
        while len(donnees) % 4: donnees.append(0)
        x = np.ascontiguousarray(x); j["bufferViews"].append({"buffer": 0, "byteLength": x.nbytes, "byteOffset": len(donnees), "target": cible}); donnees.extend(x.tobytes()); a = {"bufferView": len(j["bufferViews"]) - 1, "componentType": 5126 if x.dtype == np.float32 else 5123, "count": len(x)}
        if genre == "POSITION": a["max"], a["min"] = [float(v) for v in x.max(0)], [float(v) for v in x.min(0)]
        a["type"] = {1: "SCALAR", 2: "VEC2", 3: "VEC3"}[1 if x.ndim == 1 else x.shape[1]]; j["accessors"].append(a); return len(j["accessors"]) - 1
    ma = next((i for i, x in enumerate(j["materials"]) if x["name"] == MATIERE["name"]), None)
    if ma is None: j["materials"].append(copy.deepcopy(MATIERE)); ma = len(j["materials"]) - 1
    else: assert j["materials"][ma]["extensions"] == MATIERE["extensions"], "matiere homonyme differente"
    for x in EXTENSIONS:
        if x not in j["extensionsUsed"]: j["extensionsUsed"].append(x)
    bilan = []
    for v in L:
        p = noms.index(v["porteur"]); W = m.mondes({k: t for k, t in v["pose"].items() if k in anims})[p]; X = np.c_[v["V"] * vol.PO, np.ones(len(v["V"]))] @ np.linalg.inv(W).T; X = X[:, :3]; assert len(X) < 65536
        N, U = attributs(X, v["F"]); f4 = lambda x: x.astype("<f4")
        at = {"POSITION": pose(f4(X), 34962, "POSITION"), "NORMAL": pose(f4(N), 34962, "NORMAL"), "TEXCOORD_0": pose(f4(U), 34962, "TEXCOORD_0")}; ind = pose(v["F"].astype("<u2").ravel(), 34963, "indices")
        j["meshes"].append({"name": v["nom"], "primitives": [{"attributes": at, "indices": ind, "material": ma}]}); j["nodes"].append({"extensions": {"ASOBO_unique_id": {"id": v["nom"]}}, "mesh": len(j["meshes"]) - 1, "name": v["nom"]})
        j["nodes"][p].setdefault("children", []).append(len(j["nodes"]) - 1); bilan.append(dict(nom=v["nom"], porteur=v["porteur"], sommets=len(X), triangles=len(v["F"])))
    j["buffers"][0]["byteLength"] = len(donnees); j["buffers"][0]["uri"] = os.path.basename(sortie)[:-5] + ".bin"
    os.makedirs(os.path.dirname(sortie), exist_ok=True); open(sortie[:-5] + ".bin", "wb").write(donnees); ecrire(sortie, j, texte)
    c = verifie(entree, sortie, L); return dict(modele=modele, entree=entree, sortie=sortie, volumes=bilan, controle=c, sommets_avant=compte(avant)[0], triangles_avant=compte(avant)[1], sommets_apres=compte(j)[0], triangles_apres=compte(j)[1])


def compte(j): return tuple(sum(j["accessors"][x]["count"] // d for me in j["meshes"] for p in me["primitives"] for x in [p["attributes"]["POSITION"] if d == 1 else p["indices"]]) for d in (1, 3))


def verifie(entree, sortie, L):
    """Compare avant et apres. Tout ecart arrete le programme ; rend les mesures."""
    _, A = lire(entree); _, B = lire(sortie); ba = open(entree[:-5] + ".bin", "rb").read() if os.path.exists(entree[:-5] + ".bin") else open(os.path.join(os.path.dirname(entree), A["buffers"][0]["uri"]), "rb").read(); bb = open(sortie[:-5] + ".bin", "rb").read()
    # 1. le fichier d'origine se retrouve a l'identique quand on retire les ajouts
    C = copy.deepcopy(B); n0 = len(A["nodes"])
    for k in ("nodes", "meshes", "materials", "accessors", "bufferViews"): assert len(C[k]) >= len(A[k]); C[k] = C[k][:len(A[k])]
    for a, n in zip(A["nodes"], C["nodes"]):
        if "children" in n:
            n["children"] = [x for x in n["children"] if x < n0]
            if not n["children"] and "children" not in a: del n["children"]
    C["extensionsUsed"] = C["extensionsUsed"][:len(A["extensionsUsed"])]; C["buffers"] = copy.deepcopy(A["buffers"]); s = lambda j: json.dumps(j, ensure_ascii=False, sort_keys=False); assert s(A) == s(C), "le contenu d'origine a change"
    assert bb[:len(ba)] == ba, "les donnees d'origine ont change"; assert B["buffers"][0]["byteLength"] == len(bb) and B["buffers"][0]["uri"] == os.path.basename(sortie)[:-5] + ".bin"
    # 2. les ajouts sont bien formes
    noms = [n["name"] for n in B["nodes"]]; assert len(set(noms)) == len(noms) and all(n.get("extensions", {}).get("ASOBO_unique_id", {}).get("id") == n["name"] for n in B["nodes"][n0:]); ref = [c for n in B["nodes"] for c in n.get("children", [])]; assert sorted(ref + B["scenes"][0]["nodes"]) == list(range(len(B["nodes"]))), "arbre des noeuds"
    for v in B["bufferViews"][len(A["bufferViews"]):]: assert v["byteOffset"] % 4 == 0 and v["byteOffset"] >= len(ba) and v["byteOffset"] + v["byteLength"] <= len(bb)
    M, ecart, dehors, n1 = Modele(sortie), 0., 0., {n: i for i, n in enumerate(noms)}
    vis = lambda m, t=None: np.concatenate([X for n, c, ma, X, I in m.morceaux(t) if "ASOBO_material_invisible" not in ma.get("extensions", {})]); O = Modele(entree); T = vis(O); lo, hi = T.min(0), T.max(0); centre = (lo + hi) / 2; rayon = np.linalg.norm(hi - lo) / 2; T2 = vis(M); assert np.array_equal(T, T2), "la partie visible a bouge"
    W0 = M.mondes(); anims = {a["name"] for a in B.get("animations", [])}
    for v in L:
        n = B["nodes"][n1[v["nom"]]]; p = B["meshes"][n["mesh"]]["primitives"][0]; X = M.lit(p["attributes"]["POSITION"]); I = M.lit(p["indices"]).astype(int).reshape(-1, 3); assert noms[M.parent[n1[v["nom"]]]] == v["porteur"] and I.max() < len(X) and np.isfinite(X).all() and vol.ferme(I)
        a = B["accessors"][p["attributes"]["POSITION"]]; assert np.array_equal(np.float32(a["min"]), X.min(0)) and np.array_equal(np.float32(a["max"]), X.max(0))
        W = M.mondes({k: t for k, t in v["pose"].items() if k in anims})[n1[v["nom"]]]; Y = X @ W[:3, :3].T + W[:3, 3]; ecart = max(ecart, np.abs(Y / vol.PO - v["V"]).max()); assert np.array_equal(I, v["F"]) and vol.volume(Y, I) > 0, "sens des faces"
        U = W0[n1[v["nom"]]]; Z = X @ U[:3, :3].T + U[:3, 3]; dehors = max(dehors, float(np.maximum(lo - Z, Z - hi).max()) / vol.PO)
    assert ecart < .01, ecart
    return dict(json_origine_identique=True, octets_origine_identiques=len(ba), empreinte_origine=hashlib.sha256(ba).hexdigest()[:16], partie_visible_identique=True, ecart_position_po=round(float(ecart), 5), depassement_boite_po=round(dehors, 2), rayon_boite_m=round(float(rayon), 3))


def ajoute_affichage(entree, sortie, modele, noms):
    """Copie d'un XML de modele, plus un composant qui affiche les volumes en meme temps que les pieces. noms : noms des volumes presents. Rend le nombre de lignes ajoutees (0 : rien a faire)."""
    c = CONDITIONS.get(modele, {}); L = [(n, c.get(n, c.get("*"))) for n in noms if n in c or "*" in c]
    if not L: return 0
    t = open(entree, encoding="utf-8", newline="").read(); fin = "\r\n" if "\r\n" in t else "\n"; assert t.count("</CompileBehaviors>") == 1
    X = ["\t\t<!-- Volumes de collision : ils disparaissent avec les pieces qu'ils entourent -->", '\t\t<Component ID="COLLISIONS_AFFICHAGE">']
    for n, k in L: X += ['\t\t\t<UseTemplate Name="ASOBO_GT_Component_Visibility_Template">', "\t\t\t\t<NODE_ID>%s</NODE_ID>" % n, "\t\t\t\t<COMPONENT_ID>VISIBILITE_%s</COMPONENT_ID>" % n, "\t\t\t\t<VISIBILITY_CODE>%s</VISIBILITY_CODE>" % k, "\t\t\t</UseTemplate>"]
    X.append("\t\t</Component>"); i = t.index("\t</CompileBehaviors>"); u = t[:i] + fin.join(X) + fin + t[i:]; xml.dom.minidom.parseString(u.encode("utf-8")); assert u.replace(fin.join(X) + fin, "", 1) == t
    os.makedirs(os.path.dirname(os.path.abspath(sortie)), exist_ok=True); open(sortie, "w", encoding="utf-8", newline="").write(u); return len(X)


if __name__ == "__main__":
    if sys.argv[1] == "--tout":
        E, S = sys.argv[2:4]
        for m in vol.CONNUS:
            noms = set()
            for f in sorted(x for x in os.listdir(E) if re.fullmatch(re.escape(m) + r"_LOD\d+\.gltf", x)):
                b = ajoute_collisions(os.path.join(E, f), os.path.join(S, f), m); c = b["controle"]; noms |= {v["nom"] for v in b["volumes"]}
                print("%-28s %2d volumes, +%4d sommets (%6d -> %6d), +%4d triangles ; depasse la boite de %5.2f po ; ecart %.5f po ; origine identique" % (f[:-5], len(b["volumes"]), b["sommets_apres"] - b["sommets_avant"], b["sommets_avant"], b["sommets_apres"], b["triangles_apres"] - b["triangles_avant"], c["depassement_boite_po"], c["ecart_position_po"]))
            x = os.path.join(E, m + ".xml")
            if os.path.exists(x): n = ajoute_affichage(x, os.path.join(S, m + ".xml"), m, sorted(noms)); print("   %s.xml : %s" % (m, "%d lignes d'affichage ajoutees" % n if n else "rien a changer"))
    else: print(json.dumps(ajoute_collisions(*sys.argv[1:4]), indent=1, ensure_ascii=False))
