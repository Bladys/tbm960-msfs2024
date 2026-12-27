import sys; sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/src")
from sur_photo import dessine
import numpy as np, mouv_fus_escalier as K, cotes_fuselage as F
D = []
for a, c in ((-119.13, (255, 0, 0)), (-123.27, (255, 160, 0))): D.append((np.array([(*p, a) for p in (K.MP_U0, K.MP_P1, K.MP_P2)]), c))
for a, c in ((-118.52, (0, 255, 0)), (-123.88, (0, 200, 255))): D.append((np.array([(*p, a) for p in (K.MP_P1, K.MP_C, K.MP_B)]), c)); 
D.append((np.array([(*K.MP_B, -118.3), (*K.MP_B, -124.1)]), (255, 0, 255)))
D.append((np.array([(28.0, -27.8, -118.3), (28.0, -27.8, -124.1)]), (255, 255, 0)))
D.append((np.array([(*K.MP_U0, -119.13), (*K.MP_U0, -123.27)]), (255, 0, 255)))
dessine("dh_pilote", D, "ref/mp_dh.jpg", (430, 590, 660, 890), 5)
