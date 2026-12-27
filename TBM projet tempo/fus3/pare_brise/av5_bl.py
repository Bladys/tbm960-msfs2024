import sys
A=sys.argv[sys.argv.index("--")+1:]; sys.dont_write_bytecode=True; sys.path.insert(0,A[0])
import file_attente, numpy as np
import cotes_fuselage as F
for n in ("pare_brise_g","pare_brise_d"):
    k,c=F.contour(n); X=k.point(c); g=(X[:,1]>18)&(X[:,1]<26.5)&(np.abs(X[:,0])>18.5)&(X[:,2]<-112); q=X[g]; e=q[:,2]-(-87.38-1.474*q[:,1]); print("AV5",n,len(q),"points du bord arriere ; ecart a la droite a = -87,38 - 1,474 y : moyen %.2f, min %.2f, max %.2f, ecart type %.2f"%(e.mean(),e.min(),e.max(),e.std())); p=np.polyfit(q[:,1],q[:,2],1); r=q[:,2]-np.polyval(p,q[:,1]); print("AV5   droite propre a = %.2f %+.3f y ; rectitude max %.2f in"%(p[1],p[0],np.abs(r).max()),"; points par glace",len(c))
for n in ("vitre_droite","vitre_pilote"): k,c=F.contour(n); X=k.point(c); print("AV5",n,len(c),"points ; a de %.2f a %.2f"%(X[:,2].min(),X[:,2].max()))
