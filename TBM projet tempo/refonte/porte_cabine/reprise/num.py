import sys, os; sys.dont_write_bytecode=True
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","..","avion","src","fuselage")))
import numpy as np, pieces_fus_porte_cabine as P
exec(open(sys.argv[sys.argv.index("--")+1],encoding="utf8").read())
