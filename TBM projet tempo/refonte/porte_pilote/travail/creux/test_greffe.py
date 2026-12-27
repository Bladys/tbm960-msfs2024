# essai de la greffe seule, sur le maillage garde (greffe.npz)
import sys, os, numpy as np, traceback
RC="H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte_pilote/travail/creux/"; src=open(RC+"atelier_c.py",encoding="utf8").read(); i=src.index("for o in list(bpy.data.objects)"); exec(compile(src[:i],"a","exec"))
import pieces_fus_porte_pilote as P; P.trous_()
D=np.load(RC+"greffe.npz"); V,F_=D["V"],D["F"]; _p=P._pave; n=[0]
def pave(bord,trou=None,semis=None):
    n[0]+=1
    try: return _p(bord,trou,semis)
    except AssertionError as e: np.savez(RC+"pave.npz",bord=bord,trou=trou if trou is not None else np.zeros((0,2)),semis=semis if semis is not None else np.zeros((0,2))); print("line pave",n[0],e); raise
P._pave=pave
try: V2,F2=P.greffe_poche(V,F_); print("line greffe ok",len(F2))
except Exception: traceback.print_exc()
