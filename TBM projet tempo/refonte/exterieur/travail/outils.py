# -*- coding: utf-8 -*-
"""outils.py : moteur de rendu commun de la zone exterieure ; tout ce qui est temporaire reste dans mon dossier"""
import sys, os, pickle, numpy as np
sys.dont_write_bytecode = True
sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/pause_2412/retour_2512")
import scene; from scene import *
D = "H:/TBM 980/TBM 960/TBM projet tempo/refonte/exterieur/"; W = D + "travail/"; REF = "H:/TBM 980/TBM 960/TBM projet tempo/pause_2412/retour_2512/"
scene.ICI = W; ICI = W
def net(S, immat=False): return [s for s in S if immat or not s["noeud"].startswith(("IMMAT", "GPU_CABLE", "CABLE_PP"))]
def cote(fichiers, sortie, h=700, titres=None):
    ims = [Image.open(f).convert("RGB") if isinstance(f, str) else f for f in fichiers]; ims = [i.resize((max(1, int(i.size[0] * h / i.size[1])), h), Image.LANCZOS) for i in ims]
    o = Image.new("RGB", (sum(i.size[0] for i in ims) + 6 * (len(ims) - 1), h), (255, 255, 255)); x = 0
    for i in ims: o.paste(i, (x, 0)); x += i.size[0] + 6
    o.save(sortie); return o
