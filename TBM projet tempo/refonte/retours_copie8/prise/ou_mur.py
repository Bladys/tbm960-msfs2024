import sys; sys.path[:0]=["refonte/porte6/src","refonte/avion/src/fuselage"]
import numpy as np, peau as K, pieces6_porte8 as P8
c=P8.bande_c(); l=c.stations(8.0,1.0,.2); P=K.point(c.a(l)); g=(P[:,1]>2.12)&(P[:,1]<K._y_ceinture(P[:,2])-.10); print(P[g][::12].round(2).tolist())
