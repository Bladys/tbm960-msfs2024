from pres import *
V=M["v:GAINES_ANNELEES"]; s=-3.85-V[:,2]; i=(V[:,0]>8)&(V[:,1]>-12.6)&(V[:,1]<-2)&(s>20)&(s<30); P=V[i]; d=prof(P); s=s[i]
for y in np.arange(-12.5,-2,1.0):
    for lim in (3.6,):
        j=(P[:,1]>=y)&(P[:,1]<y+1)&(d<lim)
        if j.any(): k=np.argmin(s[j]); print("y %.1f : s min %.2f (prof %.2f)  s max %.2f  prof min %.2f"%(y+.5,s[j].min(),d[j][k],s[j].max(),d[j].min()))
