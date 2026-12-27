# ce que le jeu montre dans les fentes : premiere face tournee vers la camera derriere la face de dos
import sys; sys.path.insert(0, r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/revue3/travail_dehors")
from rast import *; from collections import Counter
S = [o for o in charge(("TBM960_CAPOT_LOD0",)) if o["mat"] == "TBM960_CAPOT"]; z = np.load(D_ + "tri_g_r.npz"); print("capot seul, derriere :", Counter((S[k]["nom"] if k >= 0 else "rien") for k in z["IDO"][z["trou"]]).most_common(6))
S = charge(); rend(S, centre=[19.5, -5.8, -33.5], d=[1, 0, 0], large=9, nom="fente_g", L=700, ratio=.7, lum=(1, .3, .2)); z = np.load(D_ + "fente_g_r.npz"); print("tout, derriere :", Counter((S[k]["nom"] + "/" + S[k]["mat"] if k >= 0 else "RIEN (ciel)") for k in z["IDO"][z["trou"]]).most_common(8))
