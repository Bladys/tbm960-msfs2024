# -*- coding: utf-8 -*-
"""Liste tous les textes affichables d'une page de tablette (chaines entre guillemets du JS), sans doublon. usage : liste_textes.py dossier"""
import re, sys
s = open(sys.argv[1] + "/TBM960_Tablette.js", encoding="utf-8").read()
s = re.sub(r"/\*.*?\*/", "", s, flags=re.S); s = re.sub(r"(?m)^\s*//.*$", "", s)
t = re.findall(r'"((?:[^"\\]|\\.)*)"', s) + re.findall(r"`((?:[^`\\]|\\.)*)`", s)
v = []
for x in t:
    if x in v or not re.search(r"[A-Za-zÀ-ÿ]{2}", x): continue
    if re.match(r"^[a-z0-9_\-. #]+$", x) and " " not in x.strip(): continue            # classes, cles
    if re.match(r"^(M|L)?[-0-9MLHVZACQSTmlhvzacqst., ]+$", x): continue                   # dessins
    if re.match(r"^[A-Z0-9_ :]+(;[a-z ]+)?$", x) and ("_" in x or ":" in x): continue     # variables
    v.append(x)
print(len(v), "textes"); print("\n".join(v))
