# k108.py : ligne avant du tab de profondeur, dessus, lue sur N2PD de derriere (bl) et sur le 960 du guide p.45 : pixel -> (x, a) sur la face de dessus braquee
import numpy as np
import cam45 as C
from cam45 import M, tourne
from sansblender import E
from k39 import cam
from scipy.optimize import least_squares
v=np.load("cam45.npy"); P45=lambda P:C.pr(v,P); Pbl,_=cam("bl")
def inv(px,uv,de,s,x0,a0,face=1):
    f=lambda z: px(tourne(np.array([[s*z[0],float(M.y_plan(z[0],z[1],face)),z[1]]]),de))[0]-np.asarray(uv,float); q=least_squares(f,[x0,a0]); return q.x
if __name__=="__main__":
    lt=lambda x: float(M.ligne_tab_prof(x))
    for n,px,de,s,uv,x0 in (("bl coin int G",Pbl,-9.3,1,(3632,1619.3),13.5),("bl ligne G",Pbl,-9.3,1,(3600,1616),15),("bl vis G",Pbl,-9.3,1,(3651.5,1621.3),12.2),("bl BF int G",Pbl,-9.3,1,(3661,1646),13.3),("bl coin ext G",Pbl,-9.3,1,(2664.5,1526.5),66),("bl ligne ext G",Pbl,-9.3,1,(2700,1529.8),64),("bl BF ext G",Pbl,-9.3,1,(2666.2,1538.3),66.2),
        ("bl coin int D",Pbl,-9.3,-1,(4102.5,1615),13.5),("bl ligne D",Pbl,-9.3,-1,(4130,1611),15),("bl vis D",Pbl,-9.3,-1,(4086.5,1618),12.2),("bl BF int D",Pbl,-9.3,-1,(4145.5,1637.8),13.3),("bl ligne 4700 D",Pbl,-9.3,-1,(4700,1538),47),("bl ligne 4840 D",Pbl,-9.3,-1,(4840,1521),57),
        ("p45 coin int G",P45,v[7],1,(114.8,180.0),13.5),("p45 coin int D",P45,v[7],-1,(644.8,180.7),13.5)):
        x,a=inv(px,uv,de,s,x0,lt(x0)); print("%-18s x %6.2f a %8.2f  ligne_tab %+.2f  BF %+.2f"%(n,x,a,a-lt(x),a-float(M.bf_plan(x))))
