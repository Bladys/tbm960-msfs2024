# -*- coding: utf-8 -*-
"""Ecrit masse/<code>.cfg (311 octets au plus) : python masse.py M1 tangage roulis lacet [cle=valeur ...]   cles de [FLIGHT_TUNING], ou SECTION/cle"""
import sys, os
ICI = os.path.dirname(os.path.abspath(__file__)); code, p, r, y = sys.argv[1:5]; S = {"WEIGHT_AND_BALANCE": ["empty_weight_pitch_MOI=" + p, "empty_weight_roll_MOI=" + r, "empty_weight_yaw_MOI=" + y]}
for x in sys.argv[5:]: k, v = x.split("=", 1); s, k = k.split("/") if "/" in k else ("FLIGHT_TUNING", k); S.setdefault(s, []).append(k + "=" + v)
T = "[Version]\nmajor=1\nminor=1\n[MODULAR_MERGE]\nauto=true\n" + "".join("[%s]\n%s\n" % (s, "\n".join(l)) for s, l in S.items()); assert len(T) <= 311, len(T)
open(os.path.join(ICI, "masse", code + ".cfg"), "w", newline="\n").write(T); print(code, len(T), "octets"); print(T)
