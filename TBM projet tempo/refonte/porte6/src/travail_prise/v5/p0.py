import numpy as np,peau as K
v=K.verre("vitre_porte"); P=K.exterieur(v.a(np.array([1355.,1400.,1446.])),10.); print(P, K.ouvre(P,.55))
