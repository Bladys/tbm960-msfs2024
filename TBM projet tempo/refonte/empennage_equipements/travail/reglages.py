import sys, os
sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/empennage_equipements/outils")
from remplace import remplace
SF = "H:/TBM 980/TBM 960/TBM projet tempo/refonte/avion/src/fuselage/"
remplace(SF + "msfs.py", [('uni("TBM960_GLACE_FEUX", (.90, .92, .94), .03, 0.0, .14, genre="msfs_glass")', 'uni("TBM960_GLACE_FEUX", (.010, .011, .013), .03, 0.0, .05, genre="msfs_glass")')])
