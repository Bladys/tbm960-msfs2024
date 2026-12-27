import json,sys,numpy as np
sys.path.insert(0,"src")
import cotes_train as K
C=json.load(open("cam_garantie.json")); R=np.array(C["R"]); t=np.array(C["t"]); f=C["f"]; c=np.array(C["c"]); k1=C["k1"]
def pj(X):
    Y=(R@np.asarray(X,float).T).T+t; r=Y[...,:2]/Y[...,2:3]; q=(r**2).sum(-1,keepdims=True); return c+f*r*(1+k1*q)
def rayon(m,P0,n):
    m=np.array(m,float); r=(m-c)/f; x=r.copy()
    for _ in range(25): x=r/(1+k1*(x@x))
    D=R.T@np.r_[x,1]; O=-R.T@t; P0=np.array(P0,float); n=np.array(n,float); return O+D*((P0-O)@n)/(D@n)
if __name__=="__main__":
    for n,X in [("tourillon D",(-5.9,-20.6,-50.5)),("tourillon G",(5.9,-20.6,-50.5)),("verin oeil",K.AXE_VERIN),("verin ar",K.VERIN_AR),("verin 1/3",tuple(np.array(K.AXE_VERIN)*.67+np.array(K.VERIN_AR)*.33)),("verin 2/3",tuple(np.array(K.AXE_VERIN)*.33+np.array(K.VERIN_AR)*.67)),("coin bas ar D",(-6.5,-25.15,-88.5)),("coin haut ar D",(-6.5,-9.7,-88.5)),("coin bas ar G",(6.5,-25.15,-88.5)),("coin haut ar G",(6.5,-9.7,-88.5)),("porte D bas ar",(-5.5,-31.5,-88)),("porte D charn ar",(-6.45,-25.15,-88))]:
        print("%-18s"%n,np.round(X,1),"->",np.round(pj(X),1))
    # le tube : droite inconnue passant par les rayons (237,200) et (247,222) ; hypothese extremite avant sur le galet, le verin...
    for a in (-55,-60,-65,-70,-75,-80,-85,-88.5): print(a,"rayon haut",np.round(rayon((237,200),(0,0,a),(0,0,1)),2),"rayon trou",np.round(rayon((247,222),(0,0,a),(0,0,1)),2),"diam 8 px =",round(8*(-16.8-a)/f,2))
