# -*- coding: utf-8 -*-
"""essai : execute le module depuis mon dossier (essai_puits.py) sans toucher au fichier que lisent les voisins ; affiche les triangles par piece et la premiere erreur de chacune"""
import sys, os, traceback, importlib.util, time
W = r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/"; sys.dont_write_bytecode = True; sys.path[:0] = [W + "commun", W + "aile"]
import chemin, file_attente, bpy
import geo
sp = importlib.util.spec_from_file_location("essai_puits", W + "travail/aile/puits/essai_puits.py"); m = importlib.util.module_from_spec(sp); t = time.time()
try:
    sp.loader.exec_module(m); L = m.pieces(); n = 0
    for d in L:
        o = d["p"]
        if not hasattr(o, "data"): o = geo.objet(o, d["nom"])
        o.data.calc_loop_triangles(); k = len(o.data.loop_triangles); n += k; print("  %-24s %6d" % (d["nom"], k))
    print("TOTAL", n, "en %.1f s" % (time.time() - t))
except Exception: traceback.print_exc()
