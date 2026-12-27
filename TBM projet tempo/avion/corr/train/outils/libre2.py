import numpy as np
D="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/corr/train/"
Z=np.load(D+"essai/balaye.npz")
def pol(P): return np.hypot(P[:,0],P[:,1]),(np.degrees(np.arctan2(P[:,1],P[:,0]))-90+720)%72,P[:,2]
fix=[n for n in Z.files if n not in ("PALE_86DB01B_1","PIED_1","CONTREPOIDS_1","EQUERRE_950_1","GALET_970_1","BILLES_1080_1","CHEMIN_PALE_1070_1")]
for c in (22,25.5,29):
    print("angle",c)
    for n in fix:
        r,t,a=pol(Z[n]); k=(np.abs(t-c)<1.5)&(a>-4.6)&(a<4.6)
        if k.any(): print("   %-20s"%n," ".join("%5.2f"%(r[k&(a>=x)&(a<x+.5)].max() if (k&(a>=x)&(a<x+.5)).any() else 0) for x in np.arange(-4.5,4.5,.5)))
r,t,a=pol(Z["CLOISON_AR"]); k=(np.abs(t-25.5)<3)
print("cloison ar : a maxi par R", [(round(x,2), round(float(a[k&(r>=x)&(r<x+.25)].max()),2)) for x in np.arange(5.5,9.8,.25) if (k&(r>=x)&(r<x+.25)).any()])
r,t,a=pol(Z["BAGUE_DEGIVRAGE"]); k=(np.abs(t-25.5)<3); print("bague : ", r[k].min(), r[k].max(), a[k].min(), a[k].max())
# espace libre minimal autour du plan a +25,5 deg : distance des points mobiles au plan
mob=["PALE_86DB01B_1","PIED_1","CONTREPOIDS_1"]; P=np.vstack([Z[n] for n in mob]); R=np.hypot(P[:,0],P[:,1]); 
for dth in (23.,24.,25.,25.5,26.,27.):
    best=[]
    for base in (dth, dth-72):
        t=np.radians(90+base); n=np.array([-np.sin(t),np.cos(t)]); u=np.array([np.cos(t),np.sin(t)]); d=np.abs(P[:,:2]@n); s=P[:,:2]@u; m=(s>5.9)&(R>5.9)&(P[:,2]<2.6)&(P[:,2]>-2.7); i=np.argmin(np.where(m,d,9)); best.append((round(float(d[i]),3),P[i].round(2).tolist()))
    print(dth,best)
