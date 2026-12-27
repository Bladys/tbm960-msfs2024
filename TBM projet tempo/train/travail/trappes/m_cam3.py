# -*- coding: utf-8 -*-
"""Camera de 3l95vt : ajustement avec une rappel de plus en plus faible vers la camera commune, puis avec les cretes."""
from m_cam import *
from m_cam import res as res0
def montre(x,r):
    print("   rot",np.round(x[:3],2),"trans",np.round(x[3:6],2),"foc %+.3f"%x[6],"portes %.1f %.1f"%(x[7],x[8]))
    for k,v in r.items():
        if k!="reg": print("      %-8s"%k,np.round(v,1))
for reg in (1.0,.3,.1,.03):
    s=least_squares(lambda x: res0(x,reg=reg),[.1,.1,.1,0,0,0,0,87,77.5],diff_step=1e-4,loss="soft_l1"); x=s.x; print("REG",reg,"cout",round(s.cost,1)); montre(x,res0(x,True,reg))
