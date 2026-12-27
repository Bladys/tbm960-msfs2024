# Ajustement final : axe de la jambe + verin + porte basse affleurante + porte de jambe articulee sur l'aile. Repere jambe detendue (voir cinematique_finale.py)
import numpy as np
from scipy.optimize import least_squares
import cinematique_finale as C
D=5.05
peau=lambda X:26.07+D+.128*X                      # silhouette de la peau d'intrados, hauteur dans le repere jambe detendue
PB=[(10,5.95),(6,6.41),(2,6.50),(-3,6.66)]       # porte basse : (h, x) de la face externe
porte=lambda h:6.385+.0813*(26+D-h)
def rotp(P,H,t): P=np.array(P,float)-H; c,s=np.cos(t),np.sin(t); return np.array([P[0]*c+P[2]*s,P[1],-P[0]*s+P[2]*c])+H   # t>0 : pied vers l'interieur
def res(z):
    v=z[:11]; q=list(C.res(v)); q[4]=(v[5]-2.2)/.3       # oeil de tige : 2.2 +- 0.3 (photo de face 960 relue)
    for h,x in PB: p=C.bouge(v,[x,0,h])[0]; q.append((p[2]-peau(p[0]))/.4)
    H=np.array([z[11],0,z[12]]); ph=z[13]
    for h in (30,5): p=rotp([porte(h),0,h],H,ph); q.append((p[2]-peau(p[0]))/.3)
    A=np.array([z[14],3.3,z[15]]); B=np.array([z[16],3.3,z[17]])
    q+=[(np.linalg.norm(C.bouge(v,A)[0]-rotp(B,H,ph))-np.linalg.norm(A-B))/.15,(A[0]-3.05)/.3,(A[2]-16.75-D)/.3,(B[0]-6.0)/.3,(B[2]-14.3-D)/.3]
    return np.array(q)
best=None
for th in (82,87,92):
    s=least_squares(res,[1.9,35.1,-.6,35.6,-np.radians(th) if np.load('cinematique.npy')[4]<0 else np.radians(th),2.2,-3.8,28.8,-26,-3.75,31.,4.4,33.4,np.radians(87),3.05,21.8,6.,19.35])
    if best is None or s.cost<best.cost: best=s
z=best.x; v=z[:11]; sd=np.sqrt(np.diag(np.linalg.pinv(best.jac.T@best.jac))); f,r,th,b,e=C.geo(v)
print('chi2 %.1f pour %d observations, %d inconnues'%(2*best.cost,len(best.fun),len(z))); print('residus',np.round(best.fun,1))
b2=C.bouge(v,b)[0]; w=C.bouge(v,[0,0,0])[0]; Le=np.linalg.norm(b-e); Lr=np.linalg.norm(b2-e); u=(f-r)/np.linalg.norm(f-r)
print('rotule avant (%.2f+-%.2f, 16.9, %.2f+-%.2f) arriere (%.2f+-%.2f, -4.6, %.2f+-%.2f)'%(f[0],sd[0],f[2],sd[1],r[0],sd[2],r[2],sd[3]))
print('basculement %.1f+-%.1f ; rayon %.2f ; roue relevee'%(abs(np.degrees(th)),np.degrees(sd[4]),np.linalg.norm(np.cross(-r,u))),w)
print('oeil de tige',b,'->',b2,' oeil arriere',e,' verin %.2f / %.2f course %.2f rapport %.3f'%(Le,Lr,Le-Lr,Le/Lr))
print('charniere porte X %.2f+-%.2f h %.2f+-%.2f fermee %.1f'%(z[11],sd[11],z[12],sd[12],np.degrees(z[13])),' au dessus de la peau : avant %.2f arriere %.2f charniere %.2f'%(f[2]-peau(f[0]),r[2]-peau(r[0]),z[12]-peau(z[11])))
y0=-46.5-D; pr=lambda P:'x %.1f a %.1f y %.1f'%(76.26+P[0],-161.08+P[1],y0+P[2])
print('projet : avant',pr(f),'| arriere',pr(r),'| oeil arriere verin',pr(e),'| oeil tige bas',pr(b),'| haut',pr(b2),'| roue bas',pr([0,0,0]),'| haut',pr(w))
for q in np.linspace(0,1,11):
    P=C.bouge(v,[0,0,0],q)[0]; bb=C.bouge(v,b,q)[0]; print('  %5.1f deg roue %s | verin %.2f | oeil tige %s'%(abs(np.degrees(th))*q,pr(P),np.linalg.norm(bb-e),pr(bb)))
np.save('cinematique_avec_portes.npy',z)
