# -*- coding: utf-8 -*-
"""essai_textes.py (sans Blender) : chaque texte ou pictogramme de travail/textes.json repose-t-il sur une surface ? Rend l'ecart (mm) entre le texte et la surface dessous, point par point."""
import sys, json; sys.dont_write_bytecode = True; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src/poste/sieges/src")
import sans_blender
from textes import *

if __name__ == "__main__":
    finitions(); S = surfaces(); mal = 0
    for e in json.load(open(T + "textes.json", encoding="utf8")):
        g, F = ecarts(e, S); ok = np.isfinite(g).all() and g.min() > .02 and g.max() < .6 and F.min() > .9; mal += not ok
        if not ok or "tout" in sys.argv: print("%s %-20s %-30s ecart %s" % ("  " if ok else "!!", e["noeud"], repr(e["t"] if e["genre"] == "texte" else "(dessin)")[:30], np.round(g, 2).tolist()))
    print("a revoir :", mal)
