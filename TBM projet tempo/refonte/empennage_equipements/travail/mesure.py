# mesures rapides sur le module de la queue, dans Blender sans fenetre
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src", "fuselage"))
import numpy as np, pieces_fus_empennage as E
np.set_printoptions(precision=3, suppress=True, linewidth=200)
exec(open(sys.argv[-1], encoding="utf-8").read())
