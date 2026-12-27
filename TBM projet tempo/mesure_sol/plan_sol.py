import sys; sys.path.insert(0,'mesure_sol')
import numpy as np
from mesures import SOL
R=np.load('mesure_sol/p1_coupe.npy',allow_pickle=True).item(); c2=np.load('mesure_sol/p2_coupe.npy'); c3=np.load('mesure_sol/p3_coupe.npy'); cb=np.load('mesure_sol/p1_cable_bas.npy')
G=[]    # groupe, x, y, a
for k,v in R.items(): G.append(('p1 '+k,v[:,2],v[:,3],v[:,4]))
G.append(('p2 AV_G',*(c2[c2[:,0]==0][:,i] for i in (3,4,5)))); G.append(('p2 AR_G',*(c2[c2[:,0]==1][:,i] for i in (3,4,5))))
G.append(('p3 cale AR nez',c3[:,2],c3[:,3],c3[:,4]))
fin=np.array([[96.7,-52.307,-43.726],[97.045,-52.304,-44.229],[97.401,-52.301,-44.721],[97.758,-52.291,-45.508],[98.77,-52.291,-46.627],[99.009,-52.29,-46.912],[99.254,-52.288,-47.168]]); G.append(('p1 cable disparait',fin[:,0],fin[:,1],fin[:,2]))
s=(cb[:,0]>560)&(cb[:,0]<692); G.append(('p1 cable s enfonce',cb[s,5],cb[s,6],cb[s,7]))
M=np.array([[np.mean(x),np.median(y),np.mean(a)] for _,x,y,a in G]); 
print('%-22s %8s %8s %8s  %7s %7s'%('point','x','a','y','prevu','ecart'))
for (n,x,y,a),m in zip(G,M): print('%-22s %8.2f %8.2f %8.3f  %7.3f %+7.3f in = %+4.0f mm'%(n,m[0],m[2],m[1],SOL(m[2]),m[1]-SOL(m[2]),25.4*(m[1]-SOL(m[2]))))
def plan(X,Y,A,w=None,quad=False):
    x0,a0=100.,-45.; B=[np.ones_like(X),X-x0,A-a0]+([(X-x0)**2,(X-x0)*(A-a0),(A-a0)**2] if quad else []); B=np.stack(B,1); w=np.ones_like(X) if w is None else w
    c=np.linalg.lstsq(B*w[:,None],Y*w,rcond=None)[0]; return c,Y-B@c
def dire(t,s):
    X,Y,A=M[s,0],M[s,1],M[s,2]; c,e=plan(X,Y,A); print('\n'+t,': y = %.3f %+.5f (x-100) %+.5f (a+45)'%tuple(c),' eqm %.3f in, max %.3f'%(np.sqrt((e**2).mean()),np.abs(e).max())); print('   pente laterale %.2f deg, longitudinale %.2f deg ; residus '%(np.degrees(np.arctan(c[1])),np.degrees(np.arctan(c[2])))+', '.join('%s %+.2f'%(G[i][0],v) for i,v in zip(np.where(s)[0],e))); return c
n=np.array([g[0] for g in G]); ch=np.array([('AV_' in k)or('AR_' in k)or('sortie' in k)or('disparait' in k) for k in n])
c=dire('plan, chariot et cable (sans la partie qui s enfonce)',ch)
c2_=dire('plan, tout ce qui est vu, nez compris',np.ones(len(n),bool))
for nom,x,y,a in (('nez, contact physique',0,-54.29,-46.22),('nez, cale AR vue',6.26,-54.502,-49.92),('roue principale G, contact physique',76.26,-53.66,-161.08),('cable non coupe',72,-53.8,-73.7),('cable non coupe',50,-53.82,-64),('cable s enfonce',80.6,-53.5,-73.7),('cable s enfonce',91.45,-52.965,-66.36)):
    q=c[0]+c[1]*(x-100)+c[2]*(a+45); print('  prolonge a (%.1f, %.1f) %-36s plan %.2f mesure %.2f ecart mesure - plan %+.2f'%(x,a,nom,q,y,y-q))
