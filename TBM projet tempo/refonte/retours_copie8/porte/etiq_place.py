import sys; sys.path[:0]=["refonte/porte6/src"]; import numpy as np, peau as K, pieces6_prise as PR
d=PR.etiquette_prise(); o=np.array(d["o"]); R=K.C("porte_pilote"); c=PR.contour(); q=K.vers_carte(o[None])[0]; print("centre y %.1f a %.1f"%(o[1],o[2]),"au pli %.1f mm"%c.proche(q)[1][0],"au bord de porte %.1f"%-R.proche(q)[1][0],"l",d["l"]*25.4,"h",d["h"]*25.4)
