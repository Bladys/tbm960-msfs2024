# -*- coding: utf-8 -*-
"""developpe un fichier, resume les notes par composant, puis enregistre l'arbre complet"""
import re, sys, collections, developpe as D
f = sys.argv[1]; k, d, out = D.charge(f); C = collections.OrderedDict(); large = int(sys.argv[3]) if len(sys.argv) > 3 else 260
for n in d.notes:
    c, s = re.match(r"\[(.*?)\] (.*)", n, re.S).groups(); C.setdefault(c, []).append(s)
print("notes :", len(d.notes))
for c, L in C.items():
    print("== %s : %d" % (c, len(L)))
    for x in list(dict.fromkeys(L))[:5]: print("   ", x[:large])
if len(sys.argv) > 2: open(sys.argv[2], "w", encoding="utf-8", newline="\n").write(D.texte(out))
