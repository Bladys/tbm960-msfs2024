# -*- coding: utf-8 -*-
"""camera globale de la photo N2PD (deux ailes a la fois) sur des points connus : axes des carenages, coins du bord de fuite ; dit ou tombent les points"""
import sys, json, math, glob
W0 = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/"; sys.path[:0] = [W0 + "commun", W0 + "aile"]
import numpy as np, cotes_aile as G
TR = W0 + "travail/aile/"
for f in glob.glob(TR + "**/cam*n2pd*.json", recursive=True):
    c = json.load(open(f)); 
    if "pos" in c: print(f[len(TR):], np.round(c["pos"], 1), "f", round(c["f"]), {k: c[k] for k in c if k not in ("R", "pos", "f", "image")})
