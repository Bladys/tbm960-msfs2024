# -*- coding: utf-8 -*-
"""Plusieurs vues libres dans le repere T en un seul lancement. blender --background --python libre.py -- <fichier.blend> <dossier> "v=nom:cx,cy,cz:dx,dy,dz:large;..." [options de voir_train.py]"""
import sys, os
ICI0 = os.path.dirname(os.path.abspath(__file__)); SRC = os.path.normpath(os.path.join(ICI0, "..", "..", "..", "src")); f = os.path.join(SRC, "voir_train.py"); __file__ = f
exec(compile(open(f, encoding="utf-8").read(), f, "exec"))
for s in Q.get("v", "").split(";"):
    if not s: continue
    n, c, d, l = s.split(":")[:4]; vue(n, K.t(*map(float, c.split(","))), K.dt(*map(float, d.split(","))), float(l), focale=float(Q.get("focale", 85)), ratio=float(Q.get("ratio", .8)))
