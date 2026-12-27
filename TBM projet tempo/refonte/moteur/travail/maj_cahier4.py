# -*- coding: utf-8 -*-
import re
F = "H:/TBM 980/TBM 960/TBM projet tempo/refonte/moteur/CAHIER.md"; t = open(F, encoding="utf-8").read()
def r(a, b):
    global t; assert t.count(a) == 1, (t.count(a), a[:80]); t = t.replace(a, b)
r("→ (20,72 ; 9,28 ; 66,30) ;", "→ (20,72 ; 9,31 ; 66,30) ;")
r("Donner à TIGE sa propre plage (`articulations.py` l. 13) : mêmes noms, même durée |", "Donner à TIGE sa propre loi, en deux temps (`articulations.py` l. 13 et 38) : mêmes noms, même durée |")
open(F, "w", encoding="utf-8", newline="\n").write(t)
# controles : nombre de lignes, sommes du tableau, tubes nommes
n = lambda s: int(s.replace(" ", "")); m = c = m2 = c2 = 0
for l in t.split("\n"):
    k = re.match(r"\| (.+?) \| (garder|retoucher|refaire|supprimer.*?|créer) \| ([\d ]+) → ([\d ]+) \|", l)
    if k:
        if k[1].endswith("*"): c += n(k[3]); c2 += n(k[4])
        else: m += n(k[3]); m2 += n(k[4])
print(t.count("\n"), "lignes ; moteur", m, "->", m2, "; capot", c, "->", c2)
inv = open("H:/TBM 980/TBM 960/TBM projet tempo/refonte/moteur/inventaire_tubes.txt", encoding="utf-8").read(); print({v: len(re.findall(r"(?m)^n\d+ +%s" % v, inv)) for v in ("GARDER", "RETOUCHER", "RACCORDER", "SUPPRIMER", "DEJA ABSENT")})
