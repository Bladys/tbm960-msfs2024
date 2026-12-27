# -*- coding: utf-8 -*-
"""prises.py : zones de clic a part (comportements/prises.json). Mesure dans le jeu le 24/12 : la souris prend la boite englobante du maillage d'un noeud, pas ses faces ; une garde levee ou une barre couvrait donc les boutons voisins.
Chaque prise est un petit pave invisible (12 triangles), enfant du noeud anime, pose dans la copie a tous les niveaux ou ce noeud existe. Matiere : celle des zones de clic de la tablette, deja eprouvee dans le jeu (invisible, sans marque de collision).
  pose(source, sortie)   ecrit <sortie>.gltf et .bin a partir de <source>.gltf, qui ne change pas
  verifie(dossier, xml)  chaque noeud cite par les comportements a tous les niveaux ou il doit l'etre ; prises : paves, matiere, parent"""
import glob, json, os, re, sys
import numpy as np
ICI = os.path.dirname(os.path.abspath(__file__)).replace("\\", "/"); sys.path.insert(0, ICI + "/../../socle"); C = ICI + "/../../comportements/"; F = C + "prises.json"
MATIERE = {"alphaMode": "OPAQUE", "doubleSided": False, "emissiveFactor": [0, 0, 0], "extras": {}, "extensions": {"ASOBO_material_invisible": {"enabled": True}}, "pbrMetallicRoughness": {"baseColorFactor": [1, 1, 1, 1], "metallicFactor": 1, "roughnessFactor": 1}, "name": "CKP_PRISE"}


def lit():
    """liste de dict nom, parent, centre (m), taille (m), dans le repere du parent"""
    if not os.path.exists(F): return []
    j = json.load(open(F, encoding="utf-8")); L = j["prises"] if isinstance(j, dict) else j; S = []
    if isinstance(L, dict): L = [dict(v, nom=k) for k, v in L.items()]
    for e in L:
        c = e.get("centre_m", e.get("centre")); t = e.get("taille_m", e.get("taille"))
        if c is None: a, b = (np.array(e[k], float) for k in (("min_m", "max_m") if "min_m" in e else ("min", "max"))); c, t = (a + b) / 2, b - a
        p = e.get("parent") or e.get("noeud"); S.append(dict(nom=e.get("nom") or p + "_PRISE", parent=p, centre=np.array(c, float), taille=np.array(t, float)))
    assert len({s["nom"] for s in S}) == len(S), "deux prises du meme nom"; assert all((s["taille"] > .0009).all() and (s["taille"] < .6).all() and (np.abs(s["centre"]) < 6).all() for s in S), "taille ou place invraisemblable"; return S


def pave(c, t):
    P, N, U, T = [], [], [], []
    for k in range(3):
        for s in (-1, 1):
            u, v = np.eye(3)[(k + 1) % 3], np.eye(3)[(k + 2) % 3]; n = np.eye(3)[k] * s; u = u * s; b = len(P)      # u x v = n : faces tournees vers dehors
            for a, e, q in ((-1, -1, (0, 0)), (1, -1, (1, 0)), (1, 1, (1, 1)), (-1, 1, (0, 1))): P.append(c + t / 2 * (n + a * u + e * v)); N.append(n); U.append(q)
            T += [b, b + 1, b + 2, b, b + 2, b + 3]
    return np.array(P, np.float32), np.array(N, np.float32), np.array(U, np.float32), np.array(T, np.uint16)


def pose(source, sortie, L=None):
    import gltf_ecrit
    L = lit() if L is None else L; d = gltf_ecrit.Doc(source); j = d.j; I = {n["name"]: i for i, n in enumerate(j["nodes"])}; faits = []; m = None
    for e in L:
        if e["parent"] not in I: continue
        assert e["nom"] not in I, "noeud deja la : " + e["nom"]
        if m is None: m = len(j["materials"]); j["materials"].append(json.loads(json.dumps(MATIERE)))
        P, N, U, T = pave(e["centre"], e["taille"]); at = {"POSITION": d.ajoute(P, True, 34962), "NORMAL": d.ajoute(N, False, 34962), "TEXCOORD_0": d.ajoute(U, False, 34962)}; j["meshes"].append({"name": e["nom"], "primitives": [{"attributes": at, "indices": d.ajoute(T, False, 34963), "material": m}]})
        i = len(j["nodes"]); j["nodes"].append({"name": e["nom"], "extensions": {"ASOBO_unique_id": {"id": e["nom"]}}, "mesh": len(j["meshes"]) - 1}); I[e["nom"]] = i; j["nodes"][I[e["parent"]]].setdefault("children", []).append(i); faits.append(e["nom"])
    x = j.setdefault("extensionsUsed", [])
    if faits and "ASOBO_material_invisible" not in x: x.append("ASOBO_material_invisible"); x.sort()
    d.ecrit(sortie); return faits


def tout(source, sortie, nom="TBM960_COCKPIT"):
    """pose les prises dans une copie des modeles de <source>. Un fichier dont le contenu n'a pas change garde sa date. Rend {niveau: noms poses}."""
    import filecmp
    L = lit(); os.makedirs(sortie + "/neuf", exist_ok=True); R = {}
    for f in sorted(glob.glob(source + "/%s_LOD*.gltf" % nom)):
        b = os.path.basename(f)[:-5]
        for x in (".gltf", ".bin"):
            if os.path.exists(sortie + "/neuf/" + b + x): os.remove(sortie + "/neuf/" + b + x)
        R[int(b[-1])] = pose(f, sortie + "/neuf/" + b + ".gltf", L)
        for x in (".gltf", ".bin"):
            a, c = sortie + "/neuf/" + b + x, sortie + "/" + b + x
            if os.path.exists(c) and filecmp.cmp(a, c, False): os.remove(a)
            else: os.replace(a, c)
    return R


def noeuds(N):
    """entrees a ajouter a noeuds.json pour que genere.py connaisse les prises : sans elles, il garde l'ancienne zone de clic"""
    return {e["nom"]: dict(parent=e["parent"], triangles=12, taille_mm=round(float(np.linalg.norm(e["taille"])) * 1000, 1), matieres=[MATIERE["name"]], objets=[], pivot_m=N[e["parent"]]["pivot_m"]) for e in lit() if e["parent"] in N}


def verifie(dossier, nom="TBM960_COCKPIT"):
    """controle des modeles poses : chaque prise a tous les niveaux ou son parent existe, sous ce parent, pave de 12 triangles a la bonne place, matiere invisible, identifiant. Rend (nombre au niveau 0, fautes)."""
    import gltf_ecrit
    L = lit(); F = []; n0 = 0
    for f in sorted(glob.glob(dossier + "/%s_LOD*.gltf" % nom)):
        d = gltf_ecrit.Doc(f); j = d.j; q = int(f[-6]); I = {n["name"]: n for n in j["nodes"]}; par = {j["nodes"][c]["name"]: n["name"] for n in j["nodes"] for c in n.get("children", [])}
        for e in L:
            if e["parent"] not in I: F += ["niveau 0 : parent %s absent" % e["parent"]] * (q == 0); continue
            n = I.get(e["nom"])
            if n is None: F.append("niveau %d : %s manque" % (q, e["nom"])); continue
            n0 += q == 0; p = j["meshes"][n["mesh"]]["primitives"]; A = j["accessors"][p[0]["attributes"]["POSITION"]]; X = np.asarray(d.D[p[0]["attributes"]["POSITION"]], float); m = j["materials"][p[0]["material"]]
            if par.get(e["nom"]) != e["parent"] or len(p) != 1 or len(d.D[p[0]["indices"]]) != 36 or n.get("extensions", {}).get("ASOBO_unique_id", {}).get("id") != e["nom"] or not m.get("extensions", {}).get("ASOBO_material_invisible", {}).get("enabled") or "ASOBO_tags" in m["extensions"] or np.abs((X.min(0) + X.max(0)) / 2 - e["centre"]).max() > 1e-5 or np.abs(X.max(0) - X.min(0) - e["taille"]).max() > 1e-5 or np.abs(np.array(A["min"]) - X.min(0)).max() > 1e-6: F.append("niveau %d : %s mal pose" % (q, e["nom"]))
    return n0, F


def cites(xml):
    """noeuds cites par les comportements"""
    t = re.sub(r"<!--.*?-->", "", open(xml, encoding="utf-8").read(), flags=re.S); return set(re.findall(r"<(?:NODE_ID|IN_BASE_NAME|NODE_ID_\w+)>\s*([A-Za-z0-9_#]+)\s*<", t)) | set(re.findall(r'<Component ID="[^"]*" Node="([^"]+)"', t))
