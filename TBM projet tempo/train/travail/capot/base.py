import sys, json, numpy as np
from unittest.mock import MagicMock
for m in ("bpy","bmesh","mathutils","mathutils.bvhtree","mathutils.kdtree","mathutils.geometry"): sys.modules.setdefault(m, MagicMock())
W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"; sys.dont_write_bytecode=True
sys.path.insert(0, W+"/train/src")
import cotes_train as K, peau_ventre as PV, pieces_capot as C
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Ro
np.set_printoptions(precision=2, suppress=True, linewidth=170)
CAM=json.load(open(W+"/train/cameras.json"))
yp=PV.y_peau
class Cam:
    def __init__(s,R,t,f,c): s.R,s.t,s.f,s.c=np.array(R,float),np.array(t,float),float(f),np.array(c,float)
    @classmethod
    def lit(k,n): c=CAM[n]; return k(c["R"],c["t"],c["f"],c["c"])
    @property
    def O(s): return -s.R.T@s.t
    def p(s,X): Y=np.atleast_2d(np.asarray(X,float))@s.R.T+s.t; return s.c+s.f*Y[:,:2]/Y[:,2:]
    def ray(s,m): d=s.R.T@np.r_[(np.asarray(m,float)-s.c)/s.f,1.0]; return s.O,d/np.linalg.norm(d)
    def plan(s,m,axe,val): o,d=s.ray(m); return o+(val-o[axe])/d[axe]*d
    def peau(s,m,dy=0.0,t0=20,t1=1500,n=3000):
        o,d=s.ray(m); g=lambda t:(o+t*d)[1]-(yp((o+t*d)[0],(o+t*d)[2])+dy); D0=(np.array([0,-25,-60.])-o)@d; T=np.linspace(max(5,D0-120),D0+120,900); v=[g(t) for t in T]
        for i in range(len(T)-1):
            if v[i]<0<=v[i+1]:
                a,b=T[i],T[i+1]
                for _ in range(40):
                    c=(a+b)/2
                    if g(c)<0: a=c
                    else: b=c
                return o+a*d
        return None
def coin(c,a,u=0.0,h=0.0,deg=None):          # point de la trappe ouverte : a u du bord libre, h au-dessus de la peau
    x=c*(.05+u); return K._pt(K.m_porte(c,K.ouverture(c) if deg is None else deg), (x, K.y_ventre(a)+h, a))
def charn(c,a): return np.array([c*K.x_charniere(a),K.y_ventre(a),a])
