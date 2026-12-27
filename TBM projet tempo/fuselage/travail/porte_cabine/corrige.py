# construit avec le contour de porte corrige (essai prive : aucun fichier commun touche)
import sys, os
SRC="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/src/"; sys.dont_write_bytecode=True; sys.path.insert(0,SRC)
import cotes_fuselage as F
F._CABINE=[("x",12.45,-197.2,2.0),("x",12.02,-240.85,3.3),("y",20.,-239.85,0),("y",10.,-239.15,0),("y",.8,-239.0,0),("y",-8.,-239.1,0),("y",-17.7,-239.3,3.3)]+list(F._CABINE[-4:])
if os.environ.get("AXE_PEAU"): F.AXES["PORTE_CABINE"]=((12.71,33.19,-196.0),(12.67,31.18,-240.0),-102.5)
t=open(SRC+"construire_fus.py",encoding="utf-8").read(); __file__=SRC+"construire_fus.py"; exec(compile(t,__file__,"exec"))
