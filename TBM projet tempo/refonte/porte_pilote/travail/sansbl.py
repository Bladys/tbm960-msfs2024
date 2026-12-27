# charge le module des pieces sans Blender (formes en numpy seulement) : essais legers, sans place dans la file
import sys, types
from unittest.mock import MagicMock
sys.dont_write_bytecode=True
for n in ("bpy","bmesh","mathutils","mathutils.geometry","mathutils.bvhtree","mathutils.kdtree"): sys.modules[n]=MagicMock()
sys.path[:0]=[sys.argv[1],sys.argv[1]+"/.."]
import numpy as _n, math as _m
class _M:
    @staticmethod
    def Translation(v): A=_n.eye(4); A[:3,3]=v; return A
    @staticmethod
    def Rotation(t,k,ax):
        c,s=_m.cos(t),_m.sin(t); A=_n.eye(4); i,j={"X":(1,2),"Y":(2,0),"Z":(0,1)}[ax]; A[i,i]=A[j,j]=c; A[i,j]=-s; A[j,i]=s; return A
sys.modules["mathutils"].Matrix=_M; sys.modules["mathutils"].Vector=lambda v: _n.array(v,float)
sys.modules["mathutils.geometry"].tessellate_polygon=lambda B:[(0,1,2)]
