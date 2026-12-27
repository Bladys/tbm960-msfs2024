# -*- coding: utf-8 -*-
"""sauve_bas.py (Blender) : forme basse provisoire (sans cartes) dans sortie/coque_bas.blend, pour l'assemblage."""
import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/coque/travail")
from monte import *
import pose
vide(); d, I = charge(); O = objets(d, I, "b", "BAS"); pose.tout(O); finalise("coque"); print(sum(tris(o) for o in O), "triangles", len(O), "objets"); sauve(os.path.join(dossier("coque", "sortie"), "coque_bas.blend"))
