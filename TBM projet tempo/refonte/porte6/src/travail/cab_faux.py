# faux bpy et mathutils : importer les modules du fuselage sous Python pour essayer la geometrie sans Blender
import sys, types; from unittest.mock import MagicMock
T="H:/TBM 980/TBM 960/TBM projet tempo/"
for m in ("bpy","bmesh","mathutils","mathutils.geometry","mathutils.bvhtree","mathutils.kdtree"): sys.modules[m]=MagicMock()
sys.path[:0]=[T+"refonte/porte6/src",T+"refonte/porte6/src/mobilier",T+"refonte/avion/src/fuselage",T+"refonte/avion/src",T+"refonte/exterieur/travail"]
