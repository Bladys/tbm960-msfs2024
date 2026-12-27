import sys; sys.dont_write_bytecode=True
W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/src"
sys.path[:0]=[W+"/fuselage",W]
import numpy as np
import pieces_fus_empennage as E
L=[]
for y0,y1 in E.rangs_derive()[:2]:
    s=np.array([y0,float(E.depart(y0))]); r=np.array([y1,float(E.fente(y1))]); print("rang",y0,y1,"bout",np.round(r,3), "x %.3f"%float(E.x_derive(*r)))
s=np.array([30.5,float(E.depart(30.5))]); r=np.array([28.2,float(E.fente(28.2))]); a1=r[1]+.6-1.5; yb=float(E.Y_TOIT3(a1))-.55; xb=float(E.x_derive(yb,a1)); print("rang noye : bout x %.3f y %.3f a %.3f ; h = max(y,28) = %.3f"%(xb,yb,a1,max(yb,28)))
x1=float(E.x_derive(*r)); q=np.array([(xb,yb,a1),(xb-.06,max(yb,28.0),a1+.01),(x1-.06,28.2,r[1]+.01),(x1,28.2,r[1])]); d1,d2=q[2]-q[0],q[3]-q[1]; n=np.cross(d1,d2); print("normale du premier quadrilatere de levre",np.round(n/np.linalg.norm(n),2),"aire %.3f"%(np.linalg.norm(n)/2))
q[1,1]=yb; d1,d2=q[2]-q[0],q[3]-q[1]; n=np.cross(d1,d2); print("avec h = y pour la levre",np.round(n/np.linalg.norm(n),2),"aire %.3f"%(np.linalg.norm(n)/2))
