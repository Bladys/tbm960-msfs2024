import json, os, re, sys, importlib
fam = sys.argv[1]; os.environ["FAMILLE"] = fam
RF = "H:/TBM 980/TBM 960/TBM projet tempo/refonte"; P = RF + "/avion/projet/model/"
sys.path.insert(0, RF + "/atelier/commun"); import chemin, famille as FA
CF = importlib.import_module("comportements_" + FA.NOM)
def comps(t):
    u = re.sub(r"(?s)<!--.*?-->", "", t)
    return {m.group(1): re.sub(r"\s+", " ", m.group(0)).strip() for m in re.finditer(r'(?s)<Component ID="(\w+)"[^>]*?(?:/>|>.*?</Component>)', u)}
for m in FA.MODELES:
    g = json.load(open(P + m + "_LOD0.gltf", encoding="utf-8")); N = {n["name"] for n in g["nodes"] if "name" in n}; A = {a["name"] for a in g.get("animations", [])}
    a = comps(open(P + m + ".xml", encoding="utf-8").read()); b = comps(CF.texte(m, N, A))
    print("%-22s service %2d genere %2d ; perdus %s ; differents %s ; nouveaux %s" % (m, len(a), len(b), sorted(set(a) - set(b)), sorted(n for n in set(a) & set(b) if a[n] != b[n]), sorted(set(b) - set(a))))
