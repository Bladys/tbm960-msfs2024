# Contrôle : tout nom ASOBO_… / WT_… cité dans le document existe dans le kit installé ; tout paramètre en capitales cité y apparaît aussi.
import re, json, sys, os
kit = json.load(open("H:/TBM 980/TBM 960/TBM projet tempo/cockpit/recherche/msfs_technique/kit/gabarits_du_kit.json", encoding="utf-8"))
ex1, wt, anc = kit["Asobo_EX1"], kit["WorkingTitle"], kit["Asobo"]
RAC = "C:/MSFS 2024 SDK/ModelBehaviorDefs/Asobo_EX1"
brut = ""
for d, _, fs in os.walk(RAC):
    for f in fs:
        if f.lower().endswith(".xml"):
            brut += open(os.path.join(d, f), encoding="utf-8-sig", errors="replace").read()
doc = ""
D = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit/recherche/msfs_technique/doc"
for f in os.listdir(D):
    doc += open(os.path.join(D, f), encoding="utf-8").read()
for p in sys.argv[1:]:
    t = open(p, encoding="utf-8").read()
    noms = sorted(set(re.findall(r"\b(?:ASOBO|Asobo)_[A-Za-z0-9_]+", t)))
    abs_ = []
    for n in noms:
        if n in ex1 or n in wt or n in anc:
            continue
        abs_.append((n, "texte du kit" if n in brut else "documentation" if n in doc else "ABSENT"))
    print(os.path.basename(p), "noms ASOBO", len(noms), "non déclarés comme gabarits :", abs_)
    par = sorted(set(re.findall(r"`([A-Z][A-Z0-9_]{5,})`", t)))
    print("  capitales absentes du kit et de la doc :", [x for x in par if x not in brut and x not in doc])
