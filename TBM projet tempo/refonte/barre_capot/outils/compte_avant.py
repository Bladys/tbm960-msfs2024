# -*- coding: utf-8 -*-
"""blender -b -P compte.py -- : ou vont les triangles de bati_moteur et de rubans_bati, appel par appel (balaye, revolution, bloc...)."""
import sys, os, collections
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "avion", "src")); sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "travail", "av"))
import bpy, geo, formes, inspect
import pieces_bati as B
C = collections.Counter()
def enveloppe_(nom, f):
    def g(*a, **k):
        r = f(*a, **k)
        fr = inspect.currentframe().f_back
        if isinstance(r, geo.Piece): C[(nom, fr.f_code.co_name, fr.f_lineno)] += sum(len(x) - 2 for x in r.f)
        return r
    return g
for n in ("balaye", "revolution", "bloc", "extrusion", "ecrou", "vis12", "bombee", "boite", "six_pans", "tige", "tube", "cordon", "_raccord_tubes", "_noeud", "lien", "_ruban", "collier"):
    if hasattr(B, n): setattr(B, n, enveloppe_(n, getattr(B, n)))
for f in ("bati_moteur", "rubans_bati"):
    C.clear(); r = getattr(B, f)(); r = r if isinstance(r, tuple) else (r,)
    print("==", f, [sum(len(x) - 2 for x in q.f) for q in r])
    for k, v in C.most_common(26): print("  %6d  %-16s dans %-16s ligne %d" % (v, *k))
