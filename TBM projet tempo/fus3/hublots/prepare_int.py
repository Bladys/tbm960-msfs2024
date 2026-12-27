# -*- coding: utf-8 -*-
"""Copie d'essai int/src = mes sources + les deux lignes demandees aux lots cabine et porte_cabine (trou de garniture commun). Sert seulement a verifier le raccord avant l'integration."""
import os, shutil
D = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fus3/hublots/"; I = D + "int/src/"
if os.path.isdir(I): shutil.rmtree(I)
shutil.copytree(D + "src", I, ignore=shutil.ignore_patterns("__pycache__"))


def change(f, a, b):
    t = open(I + f, encoding="utf-8", newline="").read(); assert t.count(a) == 1, (f, t.count(a)); open(I + f, "w", encoding="utf-8", newline="").write(t.replace(a, b))


change("pieces_fus_cabine.py", 'trous=[ouverture(k, h) for h in (("F1", "F2") if c > 0 else ("R1", "R3", "R4"))], **m)', 'trous=[_voisin("pieces_fus_vitrage", "trou_garniture")(k, h) for h in (("F1", "F2") if c > 0 else ("R1", "R3", "R4"))], **m)')
change("pieces_fus_porte_cabine.py", '[F.dans(K, "F3", F.BORD_GARNI)], -F.GARNI, .30, maille=(2.9, 5.0), petits=[rond2(', '[], -F.GARNI, .30, maille=(2.9, 5.0), petits=[__import__("pieces_fus_vitrage").trou_garniture(K, "F3", .045)] + [rond2(')
print("copie prete")
t = open(I + "pieces_fus_cabine.py", encoding="utf-8").read(); import re; print([l[:160] for l in t.split("\n") if re.match(r"YT\b", l)])
if "tablette" in __import__("sys").argv: change("pieces_fus_cabine.py", re.search(r"^YT = [0-9.]+", t, re.M).group(0), "YT = 10.2")
