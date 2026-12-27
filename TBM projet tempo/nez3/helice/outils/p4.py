# -*- coding: utf-8 -*-
"""Camera de la photo 4 (F-HAHF, 3/4 avant gauche) calee sur l'helice elle-meme : cone, vis, bouts et bords des pales au-dela de R 20."""
from vril import *
PP=np.array([877.5,280.5])
def d(L,o,s): return [(o[0]+x/s,o[1]+y/s) for x,y in L]
LE3=[(324.5,376),(329,390),(334.7,406.7),(340,419),(343.8,427.5),(351.3,441),(360.8,460),(371.7,480),(383.3,500),(398.3,520),(414,540),(415.7,548),(439.5,581),(460,608),(480.5,635.5),(505.5,664),(530.5,694.5),(553,722),(576,751),(598.6,780),(621.4,807),(642,833),(662.3,857),(680.5,881),(696.4,898)]
TE3=[(400.8,347.5),(420,363.3),(433.3,378.3),(445,394),(456.7,414),(468.3,435),(481.7,458.3),(494.2,480),(505,495),(515,515),(523,530),(529,540),(553,581),(562,594.5),(584,635.5),(601,667),(621,701),(632.7,720.7),(648.6,744.5),(660,769.5),(678,802.5),(696,835.5),(714.5,867),(732.7,907)]
LE2=[(152.5,338.8),(120,378.8),(100,401),(80,430),(60,460),(40,492.5),(20,527.5),(1.3,570)]
TE2=[(215.5,367.5),(215,395),(212.5,412.5),(206.3,430),(141.3,546.3),(120,582.5),(100,620),(80,655),(60,691.3),(40,725),(20,758.8)]
LE4=[(568,0),(541,14.8),(513.6,33),(486.4,51),(459,71.6),(441,83),(422.7,96.6)]
TE4=[(750,0),(702.3,18.2),(659,34),(620.5,48.9),(579.5,64.8),(541,79.5),(500,95.5),(459,114.8),(447.7,119.3)]
BOUTS={(0,'F'):(364.4,-568.3),(4,'F'):(1029,-99.3),(1,'F'):(-192.3,19.1),(3,'F'):(729.7,905.8)}
POINTE=(-42.3,157.8)
VIS=[(346.7,29.4),(379,42.2),(403.9,61.1),(429.7,89.4),(454,184),(452,229.5),(442.8,266),(424.2,306.4)]
SIL_H=[(0,119),(33,96),(80.5,69.4),(119,52.8),(167,41.7),(219,32.5)]
SIL_B=[(0,217),(17,239),(40,258),(69,283),(111,311),(150,334.7)]
BORD=[(439,83),(417,55.5),(389,34.7),(458,240),(446,280),(437,300),(422,320)]
A_P,L_C,R_C=22.6,26.95,9.92
def rayC(a): return R_C*K._fc(np.sqrt(np.clip((A_P-np.asarray(a,float))/L_C,0,1)))
def cam4(q):
    """q = az, el, dist, roulis, decalage de visee (2), f"""
    a,e=np.radians(q[:2]); z=np.array([np.sin(a)*np.cos(e),np.sin(e),np.cos(a)*np.cos(e)]); o=q[2]*z; x=np.cross([0,1,0],z); x/=np.linalg.norm(x); y=np.cross(z,x); r=np.radians(q[3]); c,s=np.cos(r),np.sin(r); return dict(o=o,B=np.array([c*x+s*y,-s*x+c*y,z]),f=q[6],du=np.array([q[4],q[5]]))
def pr(V,X):
    X=np.atleast_2d(np.asarray(X,float)); q=(X-V['o'])@V['B'].T; return np.stack([V['f']*q[:,0]/-q[:,2],-V['f']*q[:,1]/-q[:,2]],1)+V['du']
def sec3(k,th,b,tw,ep=1.0):
    a=np.radians(np.interp(RS,NOEUDS,tw)); c,s=np.cos(a)[:,None],np.sin(a)[:,None]; x=SEC[...,0]; y=SEC[...,1]*ep
    L=np.stack([x*c-y*s,x*s+y*c,np.repeat(RS[:,None],x.shape[1],1)],-1); return pale(th+72*k,b,L.reshape(-1,3)).reshape(*x.shape,3)
def silh4(V,k,th,b,tw,ep=1.0):
    X=sec3(k,th,b,tw,ep); Q=pr(V,X.reshape(-1,3)).reshape(*X.shape[:2],2); m=Q.mean(1); t=np.gradient(m,axis=0); t/=np.linalg.norm(t,axis=1)[:,None]; n=np.stack([-t[:,1],t[:,0]],1); h=((Q-m[:,None])*n[:,None]).sum(2); sg=np.sign(np.median(h[:,0][RS>20])); A=h*sg; i=np.arange(len(RS)); return Q[i,A.argmax(1)],Q[i,A.argmin(1)]
def cone_sil(V,haut):
    a=A_P-L_C*np.linspace(0,1,160)**2; r=rayC(a); t=np.linspace(0,2*np.pi,360,endpoint=False); Q=pr(V,np.stack([(r[:,None]*np.cos(t)).ravel(),(r[:,None]*np.sin(t)).ravel(),np.repeat(a,360)],1)).reshape(160,360,2); ax=pr(V,np.stack([0*a,0*a,a],1)); dd=ax[-1]-ax[0]; dd/=np.linalg.norm(dd); n=np.array([-dd[1],dd[0]]); n=-n if n[1]>0 else n; h=(Q-ax[0])@n; i=np.arange(160); return Q[i,h.argmax(1) if haut else h.argmin(1)]
def rayons(V,k,th,uv):
    r=np.linspace(6,46,300); t=np.radians(th+72*k); P=pr(V,np.stack([np.cos(t)*r,np.sin(t)*r,0*r],1)); e=P[-1]-P[0]; e/=np.linalg.norm(e); return np.interp((np.asarray(uv)-P[0])@e,(P-P[0])@e,r)
def angles_vis(th): return [th+36+72*j+g for j in range(5) for g in K.VIS_CONE]
