"""chaque nom en majuscules de la partie d du cahier existe-t-il dans les modeles ou les .xml du paquet ?"""
import re, os, json, glob
P = "../../cockpit_d/integration/essai/paquet/PackageSources/SimObjects/Airplanes/Rays_TBM960_Cockpit/attachments/Rays"; N, A, X = set(), {}, ""
for m in ("TBM960_TRAIN", "TBM960_TRAIN_GAUCHE", "TBM960_TRAIN_DROIT", "TBM960_HELICE", "TBM960_CALES_AVANT", "TBM960_CALES_GAUCHE", "TBM960_CALES_DROITE", "TBM960_CALES_ZONES", "TBM960_TABLETTE"):
    d = "%s/%s/model" % (P, m)
    if not os.path.isdir(d): print("dossier absent :", d); continue
    for f in os.listdir(d):
        if f.endswith(".gltf"):
            j = json.load(open(d + "/" + f, encoding="utf-8")); N |= {n.get("name", "") for n in j.get("nodes", [])}
            for a in j.get("animations", []): A[a["name"]] = 1
        if f.endswith(".xml"): X += open(d + "/" + f, encoding="utf-8", errors="replace").read()
t = open("CAHIER.md", encoding="utf-8").read(); d = t[t.index("## d)"):t.index("## e)")]; mots = sorted(set(re.findall(r"\b[A-Z][A-Z0-9_]{3,}\b", d)))
for w in mots:
    ou = [k for k, v in (("noeud", w in N), ("animation", w in A), ("xml", w in X)) if v]
    if not ou: print("introuvable tel quel :", w, "| proches :", [n for n in N if w in n][:4])
print(len(mots), "noms ; animations du paquet :", sorted(A)); print(sorted(n for n in N if "FLEXIBLE" in n)[:6], sorted(n for n in N if "FLEXIBLE" in n)[-4:]); print(sorted(n for n in N if n.startswith("HEL")))
