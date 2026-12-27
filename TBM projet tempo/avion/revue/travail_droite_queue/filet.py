import sys; sys.dont_write_bytecode=True
sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/revue/travail_droite_queue")
import bord as B, numpy as np
from ras import tex, lire
M=B.M; k=(B.c[:,0]>-.2)&(B.c[:,0]<4)&(B.c[:,1]>45)&(B.c[:,1]<97)&(B.c[:,2]<-305)&(B.c[:,2]>-370); B.F,B.P,B.c=B.F[k],B.P[k],B.c[k]; O=tex("TBM960_EMPENNAGE","COMP")
def ligne(yy):
    a=np.arange(-308-(yy-48)*1.0626+3,-308-(yy-48)*1.0626-9,-.015); x,q=B.touche(np.full(len(a),yy),a,1,-.5); uv=np.zeros((len(a),2)); P=B.P
    for i,t in enumerate(q):
        if t>=0:
            p0,p1,p2=P[t]; d=(p1[1]-p0[1])*(p2[2]-p0[2])-(p1[2]-p0[2])*(p2[1]-p0[1]); u=((yy-p0[1])*(p2[2]-p0[2])-(a[i]-p0[2])*(p2[1]-p0[1]))/d; v=((p1[1]-p0[1])*(a[i]-p0[2])-(p1[2]-p0[2])*(yy-p0[1]))/d; uv[i]=M.UV[B.F[t]].T@np.array([1-u-v,u,v])
    m=lire(O,uv)[:,2]>.35; m&=(q>=0); return a,x,m
for yy in np.arange(50,92,1.5):
    a,x,m=ligne(yy); j=np.nonzero(m)[0]
    if len(j)==0: print("y %.1f filet INVISIBLE (noye)"%yy); continue
    c=int(np.median(j)); w=len(j)*.015; s=x[j].max()-np.interp(c,[max(0,j[0]-8),min(len(x)-1,j[-1]+8)],[x[max(0,j[0]-8)],x[min(len(x)-1,j[-1]+8)]]); print("y %.1f a %.2f largeur vue %.3f saillie %.3f"%(yy,a[c],w,s))
