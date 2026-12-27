# -*- coding: utf-8 -*-
"""Fabrique une variante de reglages a partir d'une autre : python variante.py <base> <nouvelle> [SECTION/cle=valeur ...]   (valeur vide : cle retiree de la variante ; null : cle enlevee du fichier)"""
import json, os, sys
ICI = os.path.dirname(os.path.abspath(__file__)); f = lambda n: os.path.join(ICI, "reglages_%s.json" % n)
d = json.load(open(f(sys.argv[1]), encoding="utf-8"))
for x in sys.argv[3:]:
    k, v = x.split("=", 1)
    if v == "": d.pop(k, None); continue
    try: d[k] = json.loads(v)
    except ValueError: d[k] = v
    print("  %s = %s" % (k, d[k]))
json.dump(d, open(f(sys.argv[2]), "w", encoding="utf-8"), indent=1, ensure_ascii=False); print("variante %s : %d reglages" % (sys.argv[2], len(d)))
