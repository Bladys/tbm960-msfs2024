"""Ce que les programmes d'export ecriraient aujourd'hui comme comportements, calcule sans Blender depuis les noms de noeuds et d'animations d'un dossier de modeles. python base_comportements.py <dossier> <famille : avion|aile|cales> MODELE..."""
import sys, os, json, importlib
sys.dont_write_bytecode = True; R = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")); D, F, N = sys.argv[1], sys.argv[2], sys.argv[3:]
if F == "avion": sys.path.insert(0, os.path.join(R, "avion", "src")); import comportements as C
else:
    os.environ["FAMILLE"] = F; sys.path.insert(0, os.path.join(R, "atelier", "commun")); import chemin, comportements as C; CF = importlib.import_module("comportements_" + F)
    for m in N: j = json.load(open(os.path.join(D, m + "_LOD0.gltf"), encoding="utf-8")); C.MODELES[m] = CF.texte(m, {n.get("name") for n in j["nodes"]}, {a["name"] for a in j.get("animations", [])})
C.inscrit(D, tuple(N))
