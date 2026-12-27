# -*- coding: utf-8 -*-
"""petites retouches de sources, a partir de la copie d'avant (travail/avant) : chaque remplacement doit trouver exactement son texte"""
import os, shutil
T = r"H:/TBM 980/TBM 960/TBM projet tempo/refonte/"; AV = T + "decoupe/travail/avant/"; os.makedirs(AV, exist_ok=True)


class Texte:
    def __init__(s, n, neuf=False):
        s.p = T + "avion/src/" + n; q = AV + n.replace("/", "__")
        if not os.path.exists(q): shutil.copy2(s.p, q)
        s.t = open(s.p if neuf else q, encoding="utf-8").read()      # neuf : on repart du fichier actuel, pas de la copie d'avant

    def r(s, a, b, n=1):
        assert s.t.count(a) == n, (s.p, s.t.count(a), a[:140]); s.t = s.t.replace(a, b)

    def fin(s): compile(s.t, s.p, "exec"); open(s.p, "w", encoding="utf-8", newline="\n").write(s.t); print("ecrit", os.path.basename(s.p))
