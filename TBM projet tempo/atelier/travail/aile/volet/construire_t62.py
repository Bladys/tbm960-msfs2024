# -*- coding: utf-8 -*-
"""essai PRIVE : construit avec le bout interieur a t = -62 et la peau fixe a t = -68 (cotes proposees), sans toucher au fichier commun"""
import sys, os
sys.dont_write_bytecode=True; sys.path[:0]=["C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/commun","C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile"]
import chemin, cotes_aile as G
G.PLANS["volet_i"]=(G.RAIL_I,-62.0); G.PLANS["fixe_i"]=(G.RAIL_I,-68.0)
f="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/commun/construire.py"; __file__=f; exec(compile(open(f,encoding="utf-8").read(),f,"exec"),globals())
