# Table finale coherente : jambe, verin, porte de jambe, porte basse (train gauche, repere projet)
import numpy as np
from scipy.optimize import brentq
import cinematique_finale as C
z=np.load('cinematique_avec_portes.npy'); v=z[:11]; f,r,th,b,e=C.geo(v); D=5.05; y0=-46.5-D
pr=lambda P:(76.26+P[0],-161.08+P[1],y0+P[2])
H=np.array([z[11],0,z[12]]); A=np.array([z[14],3.3,z[15]]); B=np.array([z[16],3.3,z[17]]); L0=np.linalg.norm(A-B)
porte=lambda h:6.385+.0813*(26+D-h)
def rp(P,t): P=np.array(P,float)-H; c,s=np.cos(t),np.sin(t); return np.array([P[0]*c+P[2]*s,P[1],-P[0]*s+P[2]*c])+H
print('charniere porte x %.1f y %.1f ; biellette cote jambe x %.1f a %.1f y %.1f, cote porte x %.1f a %.1f y %.1f, entraxe %.2f'%(76.26+H[0],y0+H[2],*pr(A),*pr(B),L0))
g=0; dg=np.radians(8); hb=20.44
for i,q in enumerate(np.linspace(0,1,11)):
    w=C.bouge(v,[0,0,0],q)[0]; bb=C.bouge(v,b,q)[0]; a=C.bouge(v,A,q)[0]; L=np.linalg.norm(bb-e)
    fun=lambda p:np.linalg.norm(a-rp(B,p))-L0
    if i:
        ps=np.linspace(g-.05,g+.35,801); val=[fun(p) for p in ps]; R=[brentq(fun,ps[k],ps[k+1]) for k in range(800) if val[k]*val[k+1]<0]; gn=min(R,key=lambda x:abs(x-(g+dg))); dg=gn-g; g=gn
    pied=rp([porte(-1.4+D),0,-1.4+D],g); bas=C.bouge(v,[0,0,hb],q)[0]
    lo=C.bouge(v,[6.62,0,-3.7],q)[0]
    print('%5.1f deg | roue %.1f/%.1f/%.1f | verin %.2f oeil tige %.1f/%.1f/%.1f pente %.1f | porte %.1f deg pied x %.1f y %.1f | bas de fut %.1f/%.1f/%.1f | pied porte basse %.1f/%.1f/%.1f'%(abs(np.degrees(th))*q,*pr(w),L,*pr(bb),np.degrees(np.arctan2(bb[2]-e[2],bb[0]-e[0])),np.degrees(g),76.26+pied[0],y0+pied[2],*pr(bas),*pr(lo)))
u=(f-r)/np.linalg.norm(f-r); print('vecteur unitaire de l axe (x,a,y)',np.round(u,4),'lacet %.1f deg'%np.degrees(np.arctan2(u[0],u[1])),'tangage %.1f'%np.degrees(np.arcsin(u[2])))
