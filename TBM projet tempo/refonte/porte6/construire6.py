# -*- coding: utf-8 -*-
"""construire6.py (Blender, par bl) : construire_fus.py, avec les memes arguments, apres avoir branche la pose soignee de trois etiquettes de la porte pilote.
Pourquoi : a la reunion, les modules sont relus depuis leurs fichiers et pieces6_prise.py n'est jamais importe ; atlas.pose_decor posait donc « HANDLE HERE » et la plaque des limites a plat, a 0,25 mm, et le bas de la plaque s'enfoncait dans son pli (lignes hachees).
Ici : pieces6_prise._branche() -> decolle() pour pp_etiquette_prise, pieces6_porte.deroule() pour pp_limites_h et pp_limites_b. Les autres decors ne changent pas."""
import runpy, sys
F = "H:/TBM 980/TBM 960/TBM projet tempo/refonte/avion/src/fuselage"; sys.path[:0] = [F, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src"]
import pieces6_porte, pieces6_prise
pieces6_porte.plaque(); assert pieces6_prise._branche(), "atlas introuvable"; print("etiquettes de la porte : pose soignee branchee", flush=True)
if __name__ == "__main__": sys.argv[0] = F + "/construire_fus.py"; runpy.run_path(F + "/construire_fus.py", run_name="__main__")
