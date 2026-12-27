from base import *
import os
F=W+"/train/travail/capot/grilles.npz"
SS=np.arange(24.0,73.5,.5); YF=np.linspace(-23.5,9,66); XV=np.linspace(-24,24,193)
if not os.path.exists(F):
    fl=[];ve=[]
    for s in SS:
        Q=np.array(C.section(float(min(s,73.4)),240)); q=Q[Q[:,0]>0]; q=q[np.argsort(q[:,1])]; fl.append(np.interp(YF,q[:,1],q[:,0])); q=Q[Q[:,1]<-6]; q=q[np.argsort(q[:,0])]; ve.append(np.interp(XV,q[:,0],q[:,1]))
    np.savez(F,fl=np.array(fl),ve=np.array(ve))
Z=np.load(F); FL,VE=Z["fl"],Z["ve"]
def _bil(T,U,V,u,v):
    i=np.clip((u-U[0])/(U[1]-U[0]),0,len(U)-1.0001); j=np.clip((v-V[0])/(V[1]-V[0]),0,len(V)-1.0001); a=i.astype(int) if hasattr(i,"astype") else int(i); b=j.astype(int) if hasattr(j,"astype") else int(j); p,q=i-a,j-b
    return T[a,b]*(1-p)*(1-q)+T[a+1,b]*p*(1-q)+T[a,b+1]*(1-p)*q+T[a+1,b+1]*p*q
def xflanc(a,y): return _bil(FL,SS,YF,np.asarray(-3.85-np.asarray(a,float)),np.asarray(y,float))
_vk=np.array([K.y_ventre(a) for a in np.linspace(-98,-77,43)]); _va=np.linspace(-98,-77,43)
def yv(x,a):
    a=np.asarray(a,float); y=_bil(VE,SS,XV,-3.85-a,np.asarray(x,float)); return np.where(a<-77.25, y+np.interp(a,_va,_vk)-K.y_ventre(-77.25), y)
if __name__=="__main__": print(xflanc(-40,-10), yv(np.array([0.,5,10]),np.array([-45.,-60,-80])), yp(5,-60))
