import sys; sys.path[:0]=["refonte/porte6/src","refonte/avion/src/fuselage"]; import numpy as np, pieces6_porte8 as Q
a=np.arange(-125.2,-120.2,.4); print("pli",[(round(x,1),round(float(Q.y_dessus(np.array([Q._pch(x,Q.PP.XF)-Q.PLAGE]),np.array([x]))[0]),2)) for x in a]); print("bord",[(round(x,1),round(float(Q._pch(x,Q.YT)),2)) for x in a])
print(Q.repere_tirette()[:3,1].round(3)); import inspect; print(inspect.getsource(Q.retour)[:200]); print(inspect.getsource(Q.repere_tirette)[:500])
