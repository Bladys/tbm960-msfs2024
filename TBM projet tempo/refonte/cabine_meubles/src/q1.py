import sys, os
sys.path.insert(0, os.environ["SFW"])
import time; t=time.time()
import pieces_fus_cabine as CA
print("import", time.time()-t)
import numpy as np
for a in (-150.1,-165,-172.4,-180,-190,-195.4,-201,-207,-214,-220,-230,-238,-243.8):
    print("a %.1f ytab %.2f" % (a, CA.y_tab(a)))
    for y in (-15.5,-13,-9.45,-5,0,4.1,9.4,10.1,13,16):
        print("   y %6.2f  mur_d %.2f mur_g %.2f  peau -.5 %.2f  -1.2 %.2f  -1.9 %.2f -2.56 %.2f" % (y, CA.mur_d(y,a), CA.mur_g(y,a), *[CA._peau_x(y,a,-1,d) for d in (-.5,-1.2,-1.9,-2.56)]))
