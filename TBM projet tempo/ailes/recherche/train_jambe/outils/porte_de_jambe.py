# Porte de jambe : articulee sur l'aile (cols de cygne), poussee par la biellette de la jambe. Repere : X ext. depuis l'axe de jambe,
# a avant depuis l'axe de roue, H haut depuis l'axe de roue AU SOL (photo AOPA 960). H detendu = H + 5.05
import numpy as np
from scipy.optimize import least_squares, brentq
np.set_printoptions(suppress=True,precision=2,linewidth=170)
v=np.load('H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/train_jambe/outils/cinematique.npy'); D=5.05
AF,AR=16.9,-4.6; f=np.array([v[0],AF,v[1]-D]); r=np.array([v[2],AR,v[3]-D]); TH=v[4]
def rot(u,t):
    u=u/np.linalg.norm(u); K=np.array([[0,-u[2],u[1]],[u[2],0,-u[0]],[-u[1],u[0],0]]); return np.eye(3)+np.sin(t)*K+(1-np.cos(t))*K@K
leg=lambda P,t:(np.array(P,float)-r)@rot(f-r,-t).T+r
door=lambda P,H,t:(np.array(P,float)-H)@rot(np.array([0.,1,0]),t).T+H
porte=lambda h:6.385+.0813*(26-h)          # face externe de la porte sortie (AOPA, moyenne des deux cotes)
peau=lambda X:26.07+.128*X                 # silhouette de la peau d'intrados (AOPA)
print('axe jambe avant',f,'arriere',r,'basculement %.1f'%np.degrees(TH))
def flush(H,ph):   # ecart des deux bouts de la face externe a la peau quand la porte est fermee
    q=[door([porte(h),0,h],H,ph) for h in (25,0)]; return [p[2]-peau(p[0]) for p in q]
def res(z):
    H=np.array([z[0],0,z[1]]); ph=z[2]; A=np.array([z[3],3.3,z[4]]); B=np.array([z[5],3.3+z[7],z[6]])
    L0=np.linalg.norm(A-B); L1=np.linalg.norm(leg(A,TH)-door(B,H,ph))
    return np.r_[np.array(flush(H,ph))/.3,(L1-L0)/.1,(A[0]-3.05)/.3,(A[2]-16.75)/.3,(B[0]-6.0)/.3,(B[2]-14.3)/.3,(z[0]-4.45)/1.,(z[1]-28.2)/1.,z[7]/1.0]
s=least_squares(res,[4.5,28.2,np.radians(87),3.05,16.75,6.0,14.3,0.]); z=s.x; H=np.array([z[0],0,z[1]]); sd=np.sqrt(np.diag(np.linalg.pinv(s.jac.T@s.jac)))
print('chi2 %.2f'%(2*s.cost),'residus',np.round(s.fun,2))
print('charniere X %.2f+-%.2f H %.2f+-%.2f (%.2f au dessus de la peau) ; porte fermee %.1f deg'%(z[0],sd[0],z[1],sd[1],z[1]-peau(z[0]),np.degrees(z[2])))
A=np.array([z[3],3.3,z[4]]); B=np.array([z[5],3.3+z[7],z[6]]); L0=np.linalg.norm(A-B); print('biellette A',A,'B',B,'longueur entre axes %.2f'%L0)
print('repere projet : charniere x %.1f y %.1f'%(76.26+z[0],-46.5+z[1]))
g=0.; dg=np.radians(8)
for q in np.linspace(0,1,11):
    t=TH*q; fun=lambda ph:np.linalg.norm(leg(A,t)-door(B,H,ph))-L0
    if q>0:
        ps=np.linspace(g-.05,g+.35,801); val=[fun(p) for p in ps]; rac=[brentq(fun,ps[i],ps[i+1]) for i in range(800) if val[i]*val[i+1]<0]
        gn=min(rac,key=lambda x:abs(x-(g+dg))); dg=gn-g; g=gn
    pied=door([porte(-1.4),0,-1.4],H,g); haut=door([porte(26.6),0,26.6],H,g); a=leg(A,t); b=door(B,H,g)
    print('  jambe %5.1f deg -> porte %5.1f deg | pied de porte x %.1f y %.1f | haut de porte x %.1f y %.1f | biellette (jambe) x %.1f a %.1f y %.1f (porte) x %.1f a %.1f y %.1f'%(-np.degrees(t),np.degrees(g),76.26+pied[0],-46.5+pied[2],76.26+haut[0],-46.5+haut[2],76.26+a[0],-161.08+a[1],-46.5+a[2],76.26+b[0],-161.08+b[1],-46.5+b[2]))
