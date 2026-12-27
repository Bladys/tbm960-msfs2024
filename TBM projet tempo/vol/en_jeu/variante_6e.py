# -*- coding: utf-8 -*-
"""Ecrit masse/<code>.cfg (3000 octets au plus) pour un avion d'essai : python variante_6e.py CODE [SECTION/]cle=valeur ...   (section par defaut : FLIGHT_TUNING ; m:p,r,y = inerties a vide)"""
import sys, os
ICI = os.path.dirname(os.path.abspath(__file__)); code = sys.argv[1]; S = {}
for x in sys.argv[2:]:
    if x.startswith("m:"):
        for k, v in zip(("pitch", "roll", "yaw"), x[2:].split(",")): S.setdefault("WEIGHT_AND_BALANCE", []).append("empty_weight_%s_MOI=%s" % (k, v))
        continue
    k, v = x.split("=", 1); s, k = k.split("/") if "/" in k else ("FLIGHT_TUNING", k); S.setdefault(s, []).append(k + "=" + v)
T = "[Version]\nmajor=1\nminor=1\n[MODULAR_MERGE]\nauto=true\n" + "".join("[%s]\n%s\n" % (s, "\n".join(l)) for s, l in S.items()); assert len(T) <= 3000, len(T)
open(os.path.join(ICI, "masse", code + ".cfg"), "w", newline="\n").write(T); print(code, len(T), "octets"); print(T)
