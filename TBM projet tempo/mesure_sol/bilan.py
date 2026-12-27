# -*- coding: utf-8 -*-
"""Bilan : toutes les hauteurs de sol mesurees, plans ajustes, pose corrigee du chariot, relevement du cable, cales. Ecrit sol_mesure.json."""
import sys; sys.path.insert(0,'mesure_sol')
import numpy as np, json, vue
from mesures import SOL
from avion import noeud, trs
R=np.load('mesure_sol/p1_coupe.npy',allow_pickle=True).item(); c2=np.load('mesure_sol/p2_coupe.npy'); c3=np.load('mesure_sol/p3_coupe.npy'); pr=np.load('mesure_sol/p2_princ.npy'); cb=np.load('mesure_sol/p1_cable_bas.npy'); B=np.load('mesure_sol/p1_cable_bords.npy',allow_pickle=True).item()
G=[]
for k,v in R.items(): G.append(('p1 '+k,v[:,2],v[:,3],v[:,4]))
for i,k in ((0,'AV_G'),(1,'AR_G')): s=c2[:,0]==i; G.append(('p2 '+k,c2[s,3],c2[s,4],c2[s,5]))
G.append(('p2 roue principale gauche',pr[:,2],pr[:,3],pr[:,4])); G.append(('p3 cale arriere du nez',c3[:,2],c3[:,3],c3[:,4]))
for k,v in B.items():
    f=v[:,5]>.05
    if 'gauche, bord gauche' in k:
        for lo,hi in ((640,665),(665,690),(690,712),(728,738),(738,744)): s=f&(v[:,0]>=lo)&(v[:,0]<hi)&(v[:,3]<-52.25); G.append(('p1 cable %s u %d-%d'%(k,lo,hi),v[s,2],v[s,3],v[s,4]))
    else: G.append(('p1 cable '+k,v[f,2],v[f,3],v[f,4]))
s=(cb[:,0]>560)&(cb[:,0]<640); G.append(('p1 cable debut enfoncement',cb[s,5],cb[s,6],cb[s,7]))
M=np.array([[np.median(x),np.median(y),np.median(a)] for _,x,y,a in G]); L=[]
print('%-46s %4s %7s %8s %8s %8s %8s %6s  %s'%('point','nb','x','a','y sol','Y_SOL','ecart in','mm','dispersion autour d une droite (in)'))
for (n,x,y,a),m in zip(G,M):
    A=np.c_[np.ones(len(x)),x-m[0],a-m[2]]; e=y-A@np.linalg.lstsq(A,y,rcond=1e-3)[0]; d=m[1]-SOL(m[2]); print('%-46s %4d %7.2f %8.2f %8.3f %8.3f %+8.2f %+6.0f  %.3f'%(n,len(x),m[0],m[2],m[1],SOL(m[2]),d,25.4*d,e.std())); L.append(dict(point=n,nb=len(x),x=round(m[0],2),a=round(m[2],2),y_sol=round(m[1],3),y_prevu=round(float(SOL(m[2])),3),ecart_po=round(d,2),ecart_mm=round(25.4*d),dispersion_po=round(float(e.std()),3)))
n=np.array([g[0] for g in G])
def plan(s,t):
    X,Y,A=M[s,0],M[s,1],M[s,2]; c=np.linalg.lstsq(np.c_[np.ones(len(X)),X-150,A+58.4],Y,rcond=None)[0]; e=Y-np.c_[np.ones(len(X)),X-150,A+58.4]@c; print('\n%s (%d groupes) : y = %.3f %+.5f (x-150) %+.5f (a+58.4) ; eqm %.3f in, max %.3f ; laterale %.2f deg, longitudinale %.2f deg (prevue %.2f)'%(t,len(X),*c,np.sqrt((e**2).mean()),np.abs(e).max(),*np.degrees(np.arctan(c[1:])),np.degrees(np.arctan(-.005345)))); return c
ch=np.array([('AV_' in k)or('AR_' in k) for k in n]); so=np.array(['sortie' in k for k in n]); en=np.array(['cable' in k and not 'sortie' in k for k in n])
c1=plan(ch,'plan sous le chariot seul'); c2_=plan(ch|so,'chariot + sortie du cable'); c3_=plan(np.ones(len(n),bool),'un seul plan pour tout'); 
c4=plan(en,'zone x 76 a 100 (cable qui s enfonce)')
# pose du chariot : 4 roues, contact au centre du pneu
P={'AV_G':(167.91,-30.88),'AR_G':(168.35,-85.98),'AV_D':(132.09,-30.88),'AR_D':(131.65,-85.98)}
for t,c in (('plan du chariot seul',c1),('chariot + cable',c2_)):
    q={k:c[0]+c[1]*(x-150)+c[2]*(a+58.4) for k,(x,a) in P.items()}; print(t,'; relevement necessaire sous chaque roue : '+', '.join('%s %+.2f in (%+.0f mm)'%(k,v-SOL(P[k][1]),25.4*(v-SOL(P[k][1]))) for k,v in q.items()),'; centre %+.2f in (%+.0f mm), roulis %.2f deg (gauche haute), tangage %+.2f deg (cote nez haut)'%(c[0]-SOL(-58.4),25.4*(c[0]-SOL(-58.4)),np.degrees(np.arctan(c[1])),np.degrees(np.arctan(c[2])-np.arctan(-.005345))))
json.dump(dict(repere='H, pouces : x gauche, y haut, a avant ; ecart = sol mesure - Y_SOL(a)',points=L,plan_chariot=dict(y0=c1[0],par_x=c1[1],par_a=c1[2],origine=[150,-58.4])),open('mesure_sol/sol_mesure.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
