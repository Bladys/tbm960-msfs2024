# charge le module porte_pilote sans Blender, avec la table du relief gardee (PP_CACHE)  : exec(open(...).read())
import sys, os, json, time
sys.argv=["x","H:/TBM 980/TBM 960/TBM projet tempo/refonte/avion/src/fuselage"]
exec(open("H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte_pilote/travail/sansbl.py").read())
import numpy as np, math
import pieces_fus_porte_pilote as P
from pieces_fus_porte_pilote import *
