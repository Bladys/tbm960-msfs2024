# -*- coding: utf-8 -*-
import sys; sys.dont_write_bytecode=True
sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/relecture_nez/helice")
from maille import *
from scipy.spatial import cKDTree
import collections
print([ (m.get("name"),len(m["primitives"])) for m in g["meshes"]]); print("os",J); print("P",P.shape,"F",F.shape,"cone",CP.shape,CF.shape)
for i,n in enumerate(J):
    s=OS==i
    if s.any(): print(i,n,s.sum(),"min",np.round(P[s].min(0),2),"max",np.round(P[s].max(0),2))
