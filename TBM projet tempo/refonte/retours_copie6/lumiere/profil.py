# profil.py <essai> y0 cote : rouge le long de la paroi laterale (y0 pouces, cote +1 pilote / -1 copilote), en traversant le joint paroi/coque
import sys,glob,numpy as np
e,y0,c=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]); 
for ca in ("TBM960_CABINE_PAROIS","CKP_COQUE"):
    H=[]
    for f in glob.glob("refonte/retours_copie6/lumiere/ombres/%s_nuage_*.npz"%e):
        d=np.load(f); n=np.array([ca in x for x in d["noms"]]); P=d["P"]/.0254; m=n[d["m"]]&(abs(P[:,1]-y0)<1.5)&(P[:,0]*c>12)&(-d["N"][:,0]*c>.5); H.append(np.c_[P[m][:,2],P[m][:,0]*c,d["ao"][m]])
    H=np.concatenate(H)
    print(ca," ".join("%d:x%.1f/%.2f(%d)"%(a,np.median(H[g][:,1]),np.median(H[g][:,2]),g.sum()) for a in range(-126,-90,1) if (g:=(H[:,0]>=a)&(H[:,0]<a+1)).sum()>3))
