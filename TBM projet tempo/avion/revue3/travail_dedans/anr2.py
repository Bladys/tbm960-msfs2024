import numpy as np, sys
from scipy import ndimage as nd
D=sys.argv[1]; sc=np.load(D+"/scene_ouv.npz"); noms=sc["noms"]; TO=sc["TO"]; mats=sc["mats"]; TM=sc["TM"]
for v in sys.argv[2:]:
    r=np.load(D+"/ray_%s.npz"%v); F1,F2,P1,P2=r["F1"],r["F2"],r["P1"],r["P2"]; H,W=F1.shape; o1=np.where(F1>=0,TO[F1],-1); o2=np.where(F2>=0,TO[F2],-1); print("=====",v,"oeil",r["oeil"])
    ver=np.array([n.startswith(("VITRE","PP_PHARE","QUEUE_FEU")) and "CADRE" not in n for n in noms]); peau=np.array([n.startswith(("PEAU","PP_PEAU","PC_PEAU","ISSUE_PEAU","SOUTE_PORTE_PEAU")) for n in noms])
    g=(o1>=0)&ver[np.maximum(o1,0)]
    def am(m,t,mini):
        L,n=nd.label(m, np.ones((3,3))); c=np.bincount(L.ravel(),minlength=n+1); c[0]=0
        for i in np.argsort(-c)[:16]:
            if c[i]<mini: break
            y,x=np.nonzero(L==i); a=P1[y,x]; b=P2[y,x]; n1=np.unique(o1[y,x],return_counts=True); n2=np.unique(o2[y,x],return_counts=True); f=lambda q:", ".join("%s(%d)"%(noms[k] if k>=0 else "RIEN",c_) for k,c_ in sorted(zip(*q),key=lambda z:-z[1])[:3])
            lon=((x.mean()+.5)/W-.5)*360; lat=(.5-(y.mean()+.5)/H)*180
            print("  %s %d rayons lon %.0f lat %.0f | vu: %s x %.1f..%.1f y %.1f..%.1f a %.1f..%.1f | derriere: %s x %.1f y %.1f a %.1f"%(t,c[i],lon,lat,f(n1),a[:,0].min(),a[:,0].max(),a[:,1].min(),a[:,1].max(),a[:,2].min(),a[:,2].max(),f(n2),*np.median(b,axis=0)))
    am((F1!=F2)&(F1>=0),"DOS",4); am((F2<0)&~g,"TROU",1); am((o2>=0)&peau[np.maximum(o2,0)]&~g,"PEAU",1)
