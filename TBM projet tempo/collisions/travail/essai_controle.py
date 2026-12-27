# le controle avant / apres voit-il les fautes ? six alterations volontaires d'une sortie, chacune doit etre refusee
import sys, os, json, shutil
sys.path[:0] = ["H:/TBM 980/TBM 960/TBM projet tempo/collisions"]
import numpy as np, ajoute as a, volumes as v
E = "H:/TBM 980/TBM 960/TBM projet tempo/avion/projet/model/TBM960_TRAIN_GAUCHE_LOD4.gltf"; D = "H:/TBM 980/TBM 960/TBM projet tempo/collisions/travail/test/"; S = D + "TBM960_TRAIN_GAUCHE_LOD4.gltf"; m = "TBM960_TRAIN_GAUCHE"
r = a.ajoute_collisions(E, S, m); L = v.volumes(m, [n["name"] for n in json.load(open(E, encoding="utf-8"))["nodes"]]); a.verifie(E, S, L); print("sortie intacte : acceptee ;", r["controle"])
def essai(nom, f):
    j = json.load(open(S, encoding="utf-8")); b = bytearray(open(S[:-5] + ".bin", "rb").read()); T = D + "faute.gltf"; f(j, b); j["buffers"][0]["uri"] = "faute.bin"; json.dump(j, open(T, "w", encoding="utf-8"), ensure_ascii=False); open(T[:-5] + ".bin", "wb").write(b)
    try: a.verifie(E, T, L); print("  NON VU :", nom); return 1
    except AssertionError as e: print("  refuse :", nom, "->", str(e)[:70] or "assertion")
    return 0
n0 = len(json.load(open(E, encoding="utf-8"))["nodes"]); no = lambda j, n: next(x for x in j["nodes"] if x["name"] == n)
def f1(j, b): b[100] ^= 1
def f2(j, b): j["nodes"][3]["name"] += "x"
def f3(j, b): no(j, "TBM960_COL_JAMBE_G")["translation"] = [.01, 0, 0]
def f4(j, b): x = [i for i, n in enumerate(j["nodes"]) if n["name"] == "TBM960_COL_JAMBE_G"][0]; [n["children"].remove(x) for n in j["nodes"] if x in n.get("children", [])]; no(j, "COULISSE_G")["children"].append(x)
def f5(j, b): j["animations"][0]["samplers"][0]["interpolation"] = "STEP"
def f6(j, b):
    p = j["meshes"][no(j, "TBM960_COL_JAMBE_G")["mesh"]]["primitives"][0]; q = j["accessors"][p["indices"]]; o = j["bufferViews"][q["bufferView"]]["byteOffset"]; b[o:o + 6] = b[o + 4:o + 6] + b[o + 2:o + 4] + b[o:o + 2]
n = sum(essai(*x) for x in (("un bit change dans les donnees d'origine", f1), ("un noeud d'origine renomme", f2), ("un volume decale de 1 cm", f3), ("un volume accroche au mauvais noeud", f4), ("une animation modifiee", f5), ("une face retournee", f6)))
try: a.ajoute_collisions(S, D + "deux.gltf", m); n += 1; print("  NON VU : volumes ajoutes deux fois")
except AssertionError as e: print("  refuse : volumes ajoutes deux fois ->", str(e)[:60])
print("fautes non vues :", n)
