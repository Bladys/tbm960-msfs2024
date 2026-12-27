# -*- coding: utf-8 -*-
"""section du volet (plan du rail) posee sur les gabarits officiels et reels, en mm autour de l'axe virtuel"""
import sys; sys.dont_write_bytecode=True
sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile")
import numpy as np, cotes_aile as G
from PIL import Image
R="H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/volets_documents/"; O="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/volet/ref/"
for f in ("rail_interne_axes_avion_UP_TO_LDG.png","rail_externe_reel_axes_avion_UP_TO_LDG.png"):
    im=Image.open(R+f); print(f,im.size,im.mode)
    im.convert("RGB").resize((int(im.width*min(1,1500/im.width)),int(im.height*min(1,1500/im.width)))).save(O+f[:-4]+"_vu.jpg",quality=90)
