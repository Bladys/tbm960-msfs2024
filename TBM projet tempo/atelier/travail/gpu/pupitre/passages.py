# passages des commandes à 0,3, 0,6 et 1 : reprend collisions.py avec d'autres états, sans le modifier
import sys, os
CO = r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/commun"; sys.path.insert(0, CO)
import chemin, famille as FA
FA.JEUX = dict(commandes=[("t=%.1f" % t, dict(arret=t, marche=t, selecteur=t, sectionneur=t)) for t in (0, .3, .6, 1)])
__file__ = CO + "/collisions.py"; exec(compile(open(__file__, encoding="utf-8").read(), __file__, "exec"), globals())
