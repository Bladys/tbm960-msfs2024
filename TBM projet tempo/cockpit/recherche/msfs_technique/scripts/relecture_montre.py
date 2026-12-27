# Montre les entrées du JSON citées en argument (relecture) ; contrôle aussi que charger puis écrire redonne le même fichier.
import json, sys
F = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit/faits/faits_msfs_technique.json"
brut = open(F, encoding="utf-8", newline="").read()
j = json.loads(brut)
print("aller-retour identique :", json.dumps(j, ensure_ascii=False, indent=1) == brut, len(brut))
codes = sys.argv[1:]
for x in j["commandes"]:
    if x["code"] in codes:
        print(x["code"], "|", x["gravure"], "|", x["genre"], "|", x["gabarit"].replace("ASOBO_", ""), "|", x["reglage_du_kit"], "|", x["evenement_ou_variable"], "|", x["niveau"], "\n    note :", x["note"], "| origine :", x.get("origine"))
