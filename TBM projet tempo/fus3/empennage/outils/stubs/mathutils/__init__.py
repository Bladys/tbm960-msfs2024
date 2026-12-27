import numpy as np
class Vector(np.ndarray):
    def __new__(c,v): return np.asarray(v,float).view(c)
    @property
    def x(s): return float(s[0])
    @property
    def y(s): return float(s[1])
    @property
    def z(s): return float(s[2])
    def normalized(s): return Vector(np.asarray(s)/np.linalg.norm(s))
    def cross(s,o): return Vector(np.cross(np.asarray(s),np.asarray(o)))
class Matrix(np.ndarray):
    def __new__(c,v): return np.asarray(v,float).view(c)
    @staticmethod
    def Rotation(t,n,axe):
        c,s=np.cos(t),np.sin(t); M=np.eye(4)
        if axe=="X": M[1:3,1:3]=[[c,-s],[s,c]]
        elif axe=="Y": M[0,0]=c;M[0,2]=s;M[2,0]=-s;M[2,2]=c
        else: M[0:2,0:2]=[[c,-s],[s,c]]
        return M[:n,:n]
    @staticmethod
    def Translation(v): M=np.eye(4); M[:3,3]=v; return M
