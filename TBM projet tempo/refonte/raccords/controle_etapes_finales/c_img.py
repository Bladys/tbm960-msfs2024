# images citees par chaque modele, et celles que l'etape de pose ne couvre pas
import json, os, re, sys, glob
RF = "H:/TBM 980/TBM 960/TBM projet tempo/refonte"
sys.path.insert(0, RF + "/avion/src/fuselage"); import jeux_fus as J
LT = "ABFQDCGPTS"
p = ["TBM960_ETIQUETTES_"]
for l in LT:
    if l in J.JEUX:
        m = J.JEUX[l]["mat"]; p.append(m + "_" if m.startswith("TBM960_") else "TBM960_%s_" % m)
    else: print("lettre sans jeu :", l)
print("jeux connus :", "".join(J.JEUX), " prefixes 1.9 :", p)
G = {"1.9": (["FUSELAGE", "EMPENNAGE", "PORTES", "CABINE"], p), "2.2": (["MOTEUR", "CAPOT"], ["TBM960_%s_" % n for n in ("MOTEUR", "ALENTOUR", "CAPOT", "GAUFRE", "TAMIS")]),
     "2.7": (["TRAIN"], "TBM960_TRAIN_ALBD,TBM960_TRAIN_COMP,TBM960_TRAIN_NORM,TBM960_SOUTE_,TBM960_ROUE_".split(",")), "2.9": (["HELICE"], ["TBM960_HELICE_", "TBM960_CONE_"]),
     "3.3": (["AILE_GAUCHE", "AILE_DROITE", "TRAIN_GAUCHE", "TRAIN_DROIT"], "TBM960_AILE_,TBM960_VOILURE_,TBM960_MECANISME_AILE_,TBM960_TRAIN_PRINCIPAL_,TBM960_PUITS_PRINCIPAL_".split(",")),
     "3.7": (["CALES_AVANT", "CALES_GAUCHE", "CALES_DROITE"], ["TBM960_CALES_"])}
for e, (mods, pre) in G.items():
    ims = set()
    for m in mods:
        for g in glob.glob(RF + "/avion/projet/model/TBM960_%s_LOD*.gltf" % m):
            ims |= {os.path.basename(i["uri"]) for i in json.load(open(g, encoding="utf-8")).get("images", [])}
    hors = sorted(i for i in ims if not any(i.startswith(q) for q in pre))
    print(e, len(ims), "images ; hors des prefixes :", hors)
