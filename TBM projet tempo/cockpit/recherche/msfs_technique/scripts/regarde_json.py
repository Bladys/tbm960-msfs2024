# Montre la structure d'un JSON des autres domaines (lecture seule).
import json, sys
def montre(o, p=0, prof=3, nom=""):
    e = "  " * p
    if isinstance(o, dict):
        print(e + nom, "dict", len(o), list(o.keys())[:14])
        if p < prof:
            for k in list(o.keys())[:14]:
                montre(o[k], p + 1, prof, str(k))
    elif isinstance(o, list):
        print(e + nom, "liste", len(o))
        if o and p < prof:
            montre(o[0], p + 1, prof, "[0]")
    else:
        print(e + nom, "=", str(o)[:160])
for f in sys.argv[1:]:
    print("=====", f)
    montre(json.load(open(f, encoding="utf-8")))
