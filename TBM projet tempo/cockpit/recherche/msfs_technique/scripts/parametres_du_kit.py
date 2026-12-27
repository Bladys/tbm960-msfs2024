# Lit les notices @DOC du kit (Asobo_EX1) et sort, pour chaque gabarit ou fonction, la phrase et les paramètres annoncés.
import re, os, json, sys
RAC = "C:/MSFS 2024 SDK/ModelBehaviorDefs/Asobo_EX1"
sortie = {}
for d, _, fs in os.walk(RAC):
    for f in fs:
        if not f.lower().endswith(".xml"):
            continue
        p = os.path.join(d, f).replace("\\", "/")
        t = open(p, encoding="utf-8-sig", errors="replace").read()
        for m in re.finditer(r"@DOC\s+(TEMPLATE|FUNCTION|PARAMETERSFN|PARAMETERS_FN|PARAMETER_FUNCTION|[A-Z_]+)\s+(\w+)(.*?)-->", t, re.S):
            genre, nom, corps = m.groups()
            brief = re.search(r"@Brief\s+(.*)", corps)
            par = [re.sub(r"\s+", " ", x).strip() for x in re.findall(r"@Param\s+(.*)", corps)]
            sau = [re.sub(r"\s+", " ", x).strip() for x in re.findall(r"@Save\s+(.*)", corps)]
            sortie[nom] = {"genre": genre, "fichier": p.split("ModelBehaviorDefs/")[1], "phrase": brief.group(1).strip() if brief else "", "parametres": par, "enregistres": sau}
json.dump(sortie, open(sys.argv[1], "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(len(sortie))
for n in sys.argv[2:]:
    print(n, json.dumps(sortie.get(n, "SANS NOTICE"), ensure_ascii=False)[:1500])
