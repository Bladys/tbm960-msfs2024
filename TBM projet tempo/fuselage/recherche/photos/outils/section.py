# Outline of the cabin on the exact head-on photograph (AOPA 24_TBM_960_02): row by row edge position near an eye-read guide
import sys, numpy as np
from PIL import Image
im=np.asarray(Image.open(sys.argv[1]).convert("RGB")).astype(float); L=im@[.3,.59,.11]
yg=[2085,2100,2120,2140,2160,2180,2200,2220,2240,2260,2280,2300,2370,2380,2400,2420,2440]
lg=[3236,3215.6,3192.9,3174.1,3161.7,3148.5,3142.6,3138.2,3134.7,3132.1,3128.7,3124.8,3126.2,3126.2,3128.2,3130.7,3133.7]
rg=[3405,3446,3468.7,3486.5,3499.3,3509.2,3515.1,3518.1,3520.5,3523,3526,3527.9,3527.5,3527.5,3527,3526,3525]
k=np.array([1,2,3,2,1.])/9
def edge(y,x0,w=9):
    a=L[int(y)-2:int(y)+3,:].T@k      # average of 5 rows
    xs=np.arange(int(x0)-w,int(x0)+w+1); g=np.array([a[x+1:x+4].mean()-a[x-3:x].mean() for x in xs]); i=int(np.argmax(abs(g)))
    if 0<i<len(g)-1:
        p,q,r=abs(g[i-1]),abs(g[i]),abs(g[i+1]); d=.5*(p-r)/(p-2*q+r) if (p-2*q+r) else 0
    else: d=0
    return xs[i]+d,g[i]
S=291.0
rows=[]
for y in list(range(2086,2312,8))+list(range(2368,2446,8)):
    l,gl=edge(y,np.interp(y,yg,lg)); r,gr=edge(y,np.interp(y,yg,rg)); rows.append((y,l,gl,r,gr))
R=np.array(rows); c=(R[:,1]+R[:,3])/2; good=(abs(R[:,2])>5)&(abs(R[:,4])>5); cx=np.median(c[good]); print("centre x %.1f (spread %.1f)"%(cx,np.std(c[good])))
for (y,l,gl,r,gr),ci in zip(rows,c): print("y %d  left %.1f (%.0f) right %.1f (%.0f) centre %.1f  width %.1f px  half width %.3f m   z %+.3f"%(y,l,gl,r,gr,ci,r-l,(r-l)/2/S,0.938-(y-2078)/S))
# crown: top edge near the centre line
for x in (3300,3320,3330,3340,3360,3380):
    col=L[2050:2110,x-2:x+3].mean(1); g=np.array([col[i+1:i+4].mean()-col[i-3:i].mean() for i in range(3,len(col)-4)]); i=int(np.argmax(abs(g))); print("crown at x %d: y %d (%.0f)"%(x,2050+3+i,g[i]))
