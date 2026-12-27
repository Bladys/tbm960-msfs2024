# -*- coding: utf-8 -*-
# plusieurs vues dans la meme ouverture ; lit une liste JSON ; reprend le code de rendre_avion.py jusqu'aux vues
import sys, json, os
sys.dont_write_bytecode = True
i = sys.argv.index("--"); LISTE = sys.argv[i + 1]
SRC = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/src/rendre_avion.py"
t = open(SRC, encoding="utf-8").read(); k = t.index("OUVERT = dict("); code = t[:k]
glob = json.load(open(LISTE, encoding="utf-8"))
sys.argv = sys.argv[:i + 1] + [glob["projet"], glob["sortie"], "-", str(glob.get("largeur", 1600)), str(glob.get("ech", 48))] + glob.get("args", [])
g = {"__name__": "rendre"}
exec(compile(code, SRC, "exec"), g)
for v in glob["vues"]:
    v = dict(v); nom = v.pop("nom"); c = v.pop("centre"); d = v.pop("dir"); L = v.pop("large"); q = v.pop("quoi", None)
    et = v.pop("etat", {}); g["CHOIX"] = None
    g["LARGEUR"] = v.pop("largeur", glob.get("largeur", 1600))
    if q: g["Q"]["quoi"] = q; print("VUE", nom, flush=True)
    else: g["Q"].pop("quoi", None)
    v.setdefault("ratio", .7)
    v["avec_sol"] = v.pop("sol", 1) == 1
    try: g["vue"](nom, tuple(c), tuple(d), L, **v, **et)
    except Exception as e: print("ERREUR", nom, e, flush=True)
