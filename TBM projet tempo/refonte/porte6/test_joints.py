import sys; sys.dont_write_bytecode=True
S="H:/TBM 980/TBM 960/TBM projet tempo/refonte/"; sys.path[:0]=[S+"porte6/src",S+"avion/src/fuselage",S+"avion/src"]
import numpy as np, importlib; C=importlib.import_module("pieces6_cabine"); L=C.geo_joints(); print("R",type(L),len(L),type(L[0]),str(type(L[0][0])))
c=np.array([.362,.745,-5.017])/.0254; R=np.array([[.064,.071,.995],[-.74,.672,0],[-.669,-.737,.096]])
for i,e in enumerate(L):
    M_=e[0]; v=np.asarray(next(a for a in vars(M_).values() if getattr(a,"ndim",0)==2 and a.shape[1]==3),float).reshape(-1,3); w=(v-c)@R.T; g=(np.abs(w[:,2])<.5)&(w[:,1]<1.6)&(w[:,1]>.75)&(w[:,0]>-1.1)&(w[:,0]<-.6)
    if g.any(): print("R",i,len(v),int(g.sum()),v.min(0).round(2),v.max(0).round(2),e[1])
