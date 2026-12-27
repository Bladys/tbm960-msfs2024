import sys; sys.path.insert(0,'.')
from superpose import PHO, P0, S, F, T, Rot, S0
import numpy as np
from PIL import Image
def rayon(c,uv):
    c=np.asarray(c,float); u=(np.asarray(uv,float)-[c[7],c[8]])/c[6]; X=u.copy()
    for _ in range(30): r2=(X**2).sum(1,keepdims=True); X=u/(1+c[9]*r2+c[10]*r2*r2)
    d=np.c_[X,np.ones(len(X))]; R=Rot.from_rotvec(c[3:6]).as_matrix()@S0; d=d@R; return c[:3],d/np.linalg.norm(d,axis=1,keepdims=True)
def sur_paroi(c,uv,cote,d=-2.6):
    o,D=rayon(c,uv); out=[]
    for v in D:
        t=np.linspace(6,90,1700); P=o+t[:,None]*v; ok=(P[:,0]*cote>4)&(P[:,1]>8)&(P[:,1]<36)&(P[:,2]>-262)&(P[:,2]<-140); P=P[ok]
        # hauteur au-dessus de la garniture : compare |x| a la surface de meme angle
        Y0=8.; 
        th=np.arctan2(P[:,0],P[:,1]-Y0); 
        # distance radiale approchee a la surface d
        q=np.array(S.point(np.asarray(S.theta_y(np.clip(P[:,1],-10,34),P[:,2],cote)),P[:,2],d)); 
        # cherche le passage par le toit : y point - y surface a meme x
        u=np.abs(P[:,0]).copy(); 
        for _ in range(6): z=np.asarray(S.toit(cote*u,P[:,2],d)); u=u+np.abs(P[:,0])-np.abs(z[:,0])
        g=P[:,1]-z[:,1]; i=np.nonzero((g[:-1]<0)&(g[1:]>=0))[0]
        if len(i)==0: out.append([np.nan]*3); continue
        i=i[0]; w=-g[i]/(g[i+1]-g[i]); out.append(P[i]+w*(P[i+1]-P[i]))
    return np.array(out)
def pts(n,centre,demi,L,taille=700):
    f,cam,w=PHO[n]; im=Image.open(P0+"images/"+f); k=im.width/w
    from superpose import proj
    uv,z=proj(cam,np.array([centre],float)); c=uv[0]; r=cam[6]*demi/float(z[0]); return cam, np.array([[c[0]-r+u/taille*2*r, c[1]-r+v/taille*2*r] for u,v in L])
for nom,n,ce,de,L,co in (("droite","02",(-14.0,29.,-212.4),6,[(112,232),(530,163),(618,420),(618,460),(200,512)],-1),
                         ("droite coins","02",(-14.0,29.,-212.4),6,[(108,240),(570,160),(625,455),(190,512)],-1),
                         ("gauche","01",(14.0,29.8,-187.5),6,[(290,133),(525,300),(300,465),(30,330)],1),
                         ("droite 04","04",(-14.0,29.,-212.4),7,[(180,298),(375,235),(560,415),(355,440)],-1)):
    cam,uv=pts(n,ce,de,L); P=sur_paroi(cam,uv,co); print(nom); print(np.round(P,2))
