# k40.py : largeur apparente de la fente (photo et rendu) par tranches de x, et angle de visée phi (deg, dans le plan perpendiculaire à l'axe ; 0 = à la verticale du dessous, négatif = vu de l'arrière)
import json,numpy as np,sys
from sansblender import E
from k39 import cam,ech,VU,SRC,Image
def profil(vue,xa,xb,cote,u0=-2.2,u1=3.2,s=20):
    n=VU[vue]["photo"] if "photo" in VU[vue] else vue[:2]; P,c=cam(n); I=Image.open("../../recherche/empennage/photos/"+SRC[n]).convert("L"); k=I.size[0]/c["w"]; X=np.linspace(xa,xb,60); T=np.arange(u0,u1,1/s); z=E.levre_bas(X); G=np.array([P(np.stack([cote*X,E.y_plan(X,z,-1),z-t],1)) for t in T]); A=np.asarray(I).astype(float)[...,None]; p=ech(A,G[...,0]*k,G[...,1]*k)[...,0]; q=VU[vue]; r=Image.open("vues/r_%s.png"%vue).convert("L"); B=np.asarray(r).astype(float)[...,None]; m=ech(B,(G[...,0]-q["x0"])*r.size[0]/q["w"],(G[...,1]-q["y0"])*r.size[1]/q["h"])[...,0]
    return T,np.median(p,1),np.median(m,1)
def phi(vue,x,cote):
    n=VU[vue]["photo"] if "photo" in VU[vue] else vue[:2]; c=cam(n)[1]; pos=np.array(c["pos"])*[cote,1,1]; o=np.array([x,float(E.milieu_plan(x,E.axe_prof(x))),float(E.axe_prof(x))]); f=lambda t: np.array([t,float(E.milieu_plan(t,E.axe_prof(t))),float(E.axe_prof(t))]); e=f(90.)-f(40.); e/=np.linalg.norm(e); d=o-pos; d-=e*(d@e); d/=np.linalg.norm(d); U=np.array([0,0,1.])-e*e[2]; U/=np.linalg.norm(U); V=np.cross(U,e); V=V if V[1]>0 else -V; du,dv=d@U,d@V; return np.degrees(np.arctan2(-du,dv))
def bords(T,p):
    i=np.argmin(np.where((T>-1.5)&(T<2.5),p,1e9)); hi=np.median(p[T<-1.4]); lo=np.median(p[T>2.6]); a=i
    while a>0 and p[a]<(p[i]+hi)/2: a-=1
    b=i
    while b<len(p)-1 and p[b]<(p[i]+lo)/2: b+=1
    return T[a],T[i],T[b],p[i]/hi
if __name__=="__main__":
    for vue,cote in (("ri_dess",1),("ri_droit",-1),("ds_plan",-1)):
        for xa,xb in ((12,18),(20,30),(30,40),(48,54),(57,66),(76,86)):
            try: T,p,m=profil(vue,xa,xb,cote); x=.5*(xa+xb); ph=phi(vue,x,cote); a=bords(T,p); b=bords(T,m); print("%-8s x %4.0f phi %6.1f  photo lèvre %.2f fond %.2f nez %.2f (largeur %.2f, contraste %.2f) | rendu %.2f %.2f %.2f (largeur %.2f)"%(vue,x,ph,*a[:3],a[2]-a[0],a[3],*b[:3],b[2]-b[0]))
            except Exception as ex: print(vue,xa,"hors cadre",ex)
