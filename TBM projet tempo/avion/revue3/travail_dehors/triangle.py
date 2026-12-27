# nez#4 : couleur de la peau du capot, cote droit, autour de y -4..-7, a -31..-36 (texture livree), et la meme chose a gauche
import sys; sys.path.insert(0, r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/revue3/travail_dehors")
from rast import *
S = [o for o in charge(("TBM960_CAPOT_LOD0",)) if o["mat"] == "TBM960_CAPOT"]
for s, nom in ((-1, "tri_d"), (1, "tri_g")):
    rend(S, centre=[s * 19.5, -5.8, -33.5], d=[s, 0, 0], large=9, nom=nom, L=700, ratio=.7, lum=(s, .3, .2))
