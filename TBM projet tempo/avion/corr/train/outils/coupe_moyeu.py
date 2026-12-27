import numpy as np
D="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/corr/train/"
Z=np.load(D+"essai/balaye.npz")
def pol(P): return np.hypot(P[:,0],P[:,1]),(np.degrees(np.arctan2(P[:,1],P[:,0]))-90+720)%72,P[:,2]
fix=("MOYEU_AV_295","MOYEU_AR_295","BOULONS_430","ENTRETOISES","GRAISSEURS_470","JOINT_1050_1","CHEMIN_MOYEU_1090_1")
Q={n:pol(Z[n]) for n in fix}
for c in (24,25.5,27):
    s=[]
    H=np.zeros(70); N=["-"]*70
    for n in fix:
        r,t,a=Q[n]; k=np.abs(t-c)<1.0; i=((a[k]+2.8)/.1).astype(int); g=(i>=0)&(i<62); h=np.zeros(70); np.maximum.at(h,i[g],r[k][g])
        for j in range(70):
            if h[j]>H[j]: H[j]=h[j]; N[j]=n
    print(c," | ".join("%.1f:%.2f %s"%(-2.8+.1*j,H[j],N[j][:8]) for j in range(62)))
r,t,a=pol(Z["CLOISON_AR"]); k=(np.abs(t-25.5)<3); r=r[k]; a=a[k]
print("cloison", [(round(float(x),2), round(float(a[(r>=x)&(r<x+.1)].max()),2), round(float(a[(r>=x)&(r<x+.1)].min()),2)) for x in np.arange(6.3,9.85,.1) if ((r>=x)&(r<x+.1)).any()])
r,t,a=pol(Z["FAISCEAUX_DEGIVRAGE"]); print("faisceaux angle", np.histogram(t,bins=np.arange(0,73,3))[0])
