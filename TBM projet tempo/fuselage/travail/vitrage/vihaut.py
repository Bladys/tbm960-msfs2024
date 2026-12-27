import sys
from visr import *
k,c=F.contour("vitre_droite"); c=T.serre(T.direct(c),.1,.1); X=k.point(c)
A=[(386,139),(558,133),(707,108),(872,100)]; B=[(97,152),(265,144),(356,146),(490,131),(642,130)]; C=[(365,265),(515,274),(684,205),(845,190)]; D=[(247,227),(328,227),(488,237),(583,235),(664,257),(943,225)]
for dx,dy in ((0,0),(3,0),(0,2)):
    print("dx dy",dx,dy)
    for t,L,x0,y0 in (("ext",A,60,130),("ext",B,380,110),("int",C,60,130),("int",D,380,110)):
        for p in L:
            try: r=R_("zpg_vd",4.4118,x0,y0,[p],dx,dy)[0]; q=k.de_points(r[None])[0]; print("  %s (%.2f %.2f %.2f) carte (%.2f %.2f) au verre %.2f"%(t,*r,*q,np.linalg.norm(X-r,axis=1).min()))
            except Exception as ex: print("  ",t,p,"hors",type(ex).__name__)
P_=K0.point(np.concatenate([T.au_long(cc,np.arange(0,T.longueur(cc,False)[-1],.1),False) for cc,l,_ in ns["joints_cadre"]()])); m=(P_[:,0]<-17)&(P_[:,1]>27.5)&(P_[:,2]<-131.5)&(P_[:,2]>-146.6); q=k.de_points(P_[m]); q=q[np.argsort(q[:,1])]
for a in np.arange(-146,-131,1.5): g=np.abs(q[:,1]-a)<.12; print("joint a %.1f u %s au verre %s"%(a,np.round(np.unique(q[g,0].round(1)),1), np.round(np.linalg.norm(X-k.point(np.array([[q[g,0].min(),a]]))[0],axis=1).min(),2) if g.any() else "-"))
