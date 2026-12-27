"""peindre.py avec PEINTES = ("gb_fiche",) seulement dans cette execution : essai du plan de joint peint. peint_essai.py travail sortie N"""
import sys, os
sys.dont_write_bytecode = True; sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/commun")
import chemin, famille as FA
FA.PEINTES = ("gb_fiche",)
import peindre
peindre.principal(*sys.argv[1:4])
