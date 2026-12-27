# -*- coding: utf-8 -*-
# plusieurs vues en un seul lancement : -- <projet> <sortie> - <largeur> <ech> lot=<fichier json>
import sys, json, os
SRC = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/src/rendre_avion.py"
t = open(SRC, encoding="utf-8").read()
i = t.index('OUVERT = dict(PORTE_CABINE=100')
exec(compile(t[:i], SRC, "exec"), globals())
CHOIX = None
L_ = json.load(open(Q["lot"], encoding="utf-8"))
for v in L_:
    LARGEUR = int(v.pop("px", LARGEUR)); ECH_ = int(v.pop("ech", ECH)); SC.cycles.samples = ECH_
    q = v.pop("quoi", None)
    if q: Q["quoi"] = q
    elif "quoi" in Q: del Q["quoi"]
    if q: print("VUE", v["nom"], flush=True)
    et = v.pop("etat", {}); nom = v.pop("nom"); c = v.pop("centre"); d = v.pop("dir"); lg = v.pop("large")
    kw = {k: v[k] for k in ("focale", "ratio", "force", "ouvert", "avec_sol") if k in v}
    if "soleil" in v: kw["soleil"] = tuple(v["soleil"])
    try: vue(nom, tuple(c), tuple(d), lg, **kw, **et)
    except Exception as e: print("ERREUR", nom, e, flush=True)
