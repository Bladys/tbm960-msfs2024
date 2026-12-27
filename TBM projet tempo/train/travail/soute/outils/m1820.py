import sys, numpy as np; sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/travail/soute/outils"); sys.dont_write_bytecode=True
from pnp import *; from m1872b import fit,bord
np.set_printoptions(precision=2,suppress=True)
T=np.load(SP+"/train/travail/soute/outils/peau.npz")
def yp(x,a):
    X,A,Y=T["X"],T["A"],T["Y"]; i=min(max(np.searchsorted(X,abs(x))-1,0),len(X)-2); j=min(max(np.searchsorted(A,a)-1,0),len(A)-2); u=np.clip((abs(x)-X[i])/(X[i+1]-X[i]),0,1); v=np.clip((a-A[j])/(A[j+1]-A[j]),0,1)
    return (1-u)*(1-v)*Y[i,j]+u*(1-v)*Y[i+1,j]+(1-u)*v*Y[i,j+1]+u*v*Y[i+1,j+1]
def sur_peau(k,u,v,fait=None):
    """intersection du rayon avec la peau du ventre"""
    p,d=k.ray(u,v); lo=None
    ts=np.linspace(1,120,2400); f=[ (p+t*d)[1]-yp(*(p+t*d)[[0,2]]) for t in ts ]
    for i in range(len(ts)-1):
        if f[i]*f[i+1]<=0: t=ts[i]-f[i]*(ts[i+1]-ts[i])/(f[i+1]-f[i]); return p+t*d
    return np.full(3,np.nan)
if __name__=="__main__":
    G=lambda w:bord(1,w[7],0); D=lambda w:bord(-1,w[7],0); Lg=lambda w:(bord(1,-87.5,0),bord(1,-91.,0)); Lr=lambda w:(G(w),D(w))
    # trappe gauche : bord arriere x~1265 ; charniere de 800 a 1080 ; coin bas (1247,947) ; ouverture derriere
    P2=[(1268,430),(803,425),(1080,428),(1247,947),(1700,447),(1470,557)]
    F3=[lambda w:porte(1,0,-87.3),lambda w:porte(1,0,-81.4),lambda w:porte(1,0,-85.2),lambda w:porte(1,6.70,-87.3),G,D]
    L2=[((1400,433),Lg),((1550,440),Lg)]
    for f0 in ((830,80),(1700,600)):
        s,k=fit(P2,F3,L2,f0,[(x,y,a) for x in (16,24,34) for y in (-28,-33,-42) for a in (-76,-84,-92)])
        w=s.x; print("cout",round(s.cost,2),"camera",w[:7].round(2),"a arriere %.2f  u bande %.2f"%(w[7],w[8])); print(np.c_[P2,k.px([g(w) for g in F3]).round(0)].tolist())
        for n,(u,v) in dict(disque=(1500,328),disque_g=(1425,328),disque_d=(1572,328),disque_h=(1500,300),disque_b=(1500,356),port1=(1450,275),port2=(1505,150),port3=(1640,65),port4=(1780,165),port5=(1685,278),loquet_h=(1655,45),loquet_b=(1690,155),trou=(1725,385),trait=(1637,357),trait2=(1417,371),vis1=(480,235),vis2=(600,320),vis3=(800,345),vis4=(1000,355),vis5=(1210,360),joint1=(1900,225),joint2=(1800,315)).items(): print("  %-10s"%n,sur_peau(k,u,v))
    np.save(SP+"/train/travail/soute/outils/cam1820.npy",s.x)
