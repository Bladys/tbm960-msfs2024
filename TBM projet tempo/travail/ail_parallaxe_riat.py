# parallaxe de l'affine RIAT 2019 : inclinaison de la prise de vue et decalage (x,a) d'un point sorti du plan BA-BF
import numpy as np
src=np.array([[100,287],[1000,208],[1318,672]],float); dst=np.array([[239.5,-133.9],[239.5,-178.4],[200.8,-182.0]],float)
A=np.linalg.solve(np.c_[src,np.ones(3)],dst)          # px -> pouces (lignes)
M=np.linalg.inv(A[:2].T)                               # pouces (x,a) -> px (colonnes), px du recadrage x2
U,s,Vt=np.linalg.svd(M); print("px (recadrage x2) par pouce : %.2f et %.2f ; inclinaison theta = %.1f deg"%(s[0],s[1],np.degrees(np.arccos(s[1]/s[0]))))
d=Vt[1]; t=np.tan(np.arccos(s[1]/s[0])); print("direction d'inclinaison dans le plan (x,a) :",np.round(d,3)," tan theta %.3f"%t)
print("decalage pour 1 pouce de relief :  x %.3f  a %.3f pouce (au signe pres)"%(d[0]*t,d[1]*t))
# decalages observes en x sur la fente avant inferieure
P=lambda p:(np.array([p[0],p[1],1.0])@A)
for n,p,xv in (("fente ext.",(670,262),239.5),("fente int.",(945,735),200.8)):
    x,a=P(p); dx=x-xv; h=dx/(d[0]*t); print("%s : lu x %.1f a %.2f ; ecart en x %.2f in -> relief %.2f in (%.0f mm) -> ecart en a %.2f in -> a corrige %.2f"%(n,x,a,dx,h,h*25.4,h*d[1]*t,a-h*d[1]*t))
