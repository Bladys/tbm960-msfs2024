# -*- coding: utf-8 -*-
"""Comme libre.py, avec sans=MOTIF,MOTIF : objets caches (pour voir la fonderie nue)."""
import sys, os
ICI0 = os.path.dirname(os.path.abspath(__file__)); SRC = os.path.normpath(os.path.join(ICI0, "..", "..", "..", "src")); f = os.path.join(SRC, "voir_train.py"); __file__ = f
exec(compile(open(f, encoding="utf-8").read(), f, "exec"))
for o in list(bpy.data.objects):
    if any(m and m in o.name for m in Q.get("sans", "").split(",")): o.hide_render = True
for s in Q.get("v", "").split(";"):
    if not s: continue
    n, c, d, l = s.split(":")[:4]; vue(n, K.t(*map(float, c.split(","))), K.dt(*map(float, d.split(","))), float(l), focale=float(Q.get("focale", 85)), ratio=float(Q.get("ratio", .8)))
