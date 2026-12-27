import sys; T="H:/TBM 980/TBM 960/TBM projet tempo/"; sys.dont_write_bytecode=True; sys.path[:0]=[T+"cockpit_d/zones/planche_centre/src/faux",T+"cockpit_d/zones/planche_centre/src",T+"cockpit_d/socle"]
import numpy as np, bandeau as BA
for H in (0,1):
    I=BA.decale(BA.ouverture(H),-1.4); zr=BA.FOND_CASIER+BA.RC; S=BA.section_casier(I,-1.5-zr); print("H",H,"points",len(I))
    for d in (0,2,4,6):
        C=BA.rentre_cadre(S,d); e=np.roll(C,-1,0)-C; e0=np.roll(S,-1,0)-S; inv=np.flatnonzero((e*e0).sum(1)<=0); a,b=C,np.roll(C,-1,0); x=0
        for i in range(len(C)):
            for j in range(i+2,len(C)):
                if i==0 and j==len(C)-1: continue
                f=lambda p,q,r:(q[0]-p[0])*(r[1]-p[1])-(q[1]-p[1])*(r[0]-p[0])
                x+=f(a[i],b[i],a[j])*f(a[i],b[i],b[j])<0 and f(a[j],b[j],a[i])*f(a[j],b[j],b[i])<0
        print("  retrait",d,"aretes retournees",[(int(i),S[i].round(1).tolist()) for i in inv],"croisements",x,"arete mini",np.linalg.norm(e,axis=1).min().round(3))
