# -*- coding: utf-8 -*-
"""Remplace ou s'arrete : edite(dossier des sources, fichier, [(ancien, nouveau), ...]). L'ancien texte doit y etre exactement une fois ; ecrit a cote, compile, puis os.replace."""
import os, py_compile
S = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/refonte/avion/src/"


def edite(nom, R, S=S):
    f = os.path.join(S, nom); s = open(f, encoding="utf8").read()
    for a, b in R:
        assert s.count(a) == 1, (nom, s.count(a), a[:160]); s = s.replace(a, b)
    open(f + ".neuf", "w", encoding="utf8", newline="\n").write(s)
    if nom.endswith(".py"): py_compile.compile(f + ".neuf", cfile=f + ".c_", doraise=True); os.remove(f + ".c_")
    os.replace(f + ".neuf", f); print("fait", nom, len(R), "remplacements")
