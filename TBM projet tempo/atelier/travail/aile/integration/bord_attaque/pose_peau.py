# -*- coding: utf-8 -*-
"""Corrections de la zone « bord d'attaque » dans pieces_aile_peau.py : remplace ou s'arrête (le fichier est partagé)."""
import os, sys, io
F = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile/pieces_aile_peau.py"; ICI = os.path.dirname(os.path.abspath(__file__)).replace("\\", "/")
R = []
def rempl(ancien, neuf): R.append((ancien, neuf))
exec(io.open(ICI + "/" + sys.argv[1], encoding="utf-8").read())
t = io.open(F, encoding="utf-8", newline="").read(); crlf = "\r\n" in t; t0 = t
if crlf: t = t.replace("\r\n", "\n")
for i, (a, b) in enumerate(R):
    n = t.count(a)
    if n != 1: print("ARRET : remplacement", i, "trouvé", n, "fois :", a[:90]); sys.exit(1)
    t = t.replace(a, b)
if crlf: t = t.replace("\n", "\r\n")
compile(t, F, "exec")
if io.open(F, encoding="utf-8", newline="").read() != t0: print("ARRET : le fichier vient de changer, relancer"); sys.exit(1)
v = F + ".bord_attaque.tmp"; io.open(v, "w", encoding="utf-8", newline="").write(t); os.replace(v, F); print("ok :", len(R), "remplacements")
