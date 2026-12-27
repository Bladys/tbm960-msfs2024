# -*- coding: utf-8 -*-
"""remplace ou s'arrete : remplace.py <fichier.py> <changements.json> ; json : liste de [ancien, nouveau] ; chaque ancien texte doit etre present exactement une fois. Ecrit a cote, compile, puis met en place d'un seul coup."""
import sys, os, json, py_compile, time
f, j = sys.argv[1:3]; L = json.load(open(j, encoding="utf-8")) if j.endswith(".json") else None
if L is None: g = {}; exec(open(j, encoding="utf-8").read(), g); L = g["L"]
s = open(f, encoding="utf-8", newline="").read(); crlf = "\r\n" in s; s = s.replace("\r\n", "\n")
for a, b in L:
    n = s.count(a)
    if n != 1: print("ARRET : texte present %d fois : %s" % (n, a[:140].replace("\n", " | "))); sys.exit(1)
    s = s.replace(a, b)
t = f + ".pv_tmp.py"; open(t, "w", encoding="utf-8", newline="").write(s.replace("\n", "\r\n") if crlf else s); py_compile.compile(t, cfile=t + "c", doraise=True); os.remove(t + "c"); os.replace(t, f); print("remplace : %d passages dans %s" % (len(L), os.path.basename(f)))
