# anneau guide du compas haut : cylindre court cale sur son contour dans la photo b (amortisseur a .64)
import sys, numpy as np
sys.path[:0]=['C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile']
import cotes_aile as G, inv
from scipy.optimize import least_squares
np.set_printoptions(suppress=True,precision=3,linewidth=170)
BASE=np.array([G.X_JAMBE,G.Y_BAS_FUT,G.A_JAMBE]); H0=G.COMPAS_H0-BASE; B0=G.COMPAS_B0-BASE; _u=lambda v:np.asarray(v,float)/np.linalg.norm(v)
def proj(X):
    X=np.atleast_2d(X)[:,[0,2,1]]; q=(X-inv.cb)@inv.Rb; return np.column_stack([750+inv.f*q[:,0]/q[:,2],500.5-inv.f*q[:,1]/q[:,2]])
S=G._coude(H0,B0+np.array([0,6.5*.64,0]),G.L_COMPAS,(0,0,1)); s=_u(S-H0); w=np.cross([1.0,0,0],s); w=w if (w[2]>0 or w[1]>0) else -w; X=np.array([1.0,0,0])
enc=lambda P,o=H0: np.array([(P-o)@X,(P-o)@s,(P-o)@w])
near=np.array([(960,398),(964,393.5),(970,388),(976,383.5),(980,381.7),(985,381.2),(961,401.5),(965,404.5),(969,406),(974,405),(978,402.5),(982,398)]); far=np.array([(955,384.5),(960,380),(965,376),(970,372.5),(975,370.5),(979,370.5),(982,373)])
t=np.linspace(0,2*np.pi,181)
def rims(q,u):
    C=np.array([u,q[0],q[1]]); a=_u([q[2],q[3],q[4]]); e=_u(np.cross(a,[0,0,1.0])); g=np.cross(a,e); K=np.outer(np.cos(t),e)+np.outer(np.sin(t),g); R,L=q[5],q[6]; return C,a,C+a*L/2+R*K,C-a*L/2+R*K
def res(q,u):
    C,a,N,F=rims(q,u); n,f_=proj(N),proj(F); r=[np.linalg.norm(n-p,axis=1).min() for p in near]+[np.linalg.norm(f_-p,axis=1).min() for p in far]; return np.r_[r,(np.linalg.norm(q[2:5])-1)*20]
if __name__=="__main__":
    for u in (1.95,2.05,2.10,2.20):
        b=min((least_squares(res,q0,args=(u,)) for q0 in ([.23,5.9,.40,-.653,.64,.72,.6],[.1,6.0,.2,-.7,.6,.7,.7],[.2,6.0,.5,-.6,.5,.72,.5])),key=lambda r:r.cost); C,a,N,F=rims(b.x,u)
        print('u',u,'cout %.2f'%b.cost,'ecart moyen px %.2f'%np.abs(b.fun[:-1]).mean(),'centre',C,'axe',a,'R %.3f L %.3f'%(b.x[5],b.x[6]),'compas : centre',enc(C),'axe',enc(a,0*H0))
    b=least_squares(res,[.23,5.9,.40,-.653,.64,.72,.6],args=(2.10,)); C,a,N,F=rims(b.x,2.10)
    # passage du flexible : milieu a l'entree et a la sortie
    for p in ((968.3,373.5),(980.5,385.0),(975,379.5)):
        for uu in (2.05,2.15,2.25,2.35): Q=inv.pu('b',p,uu)[[0,2,1]]; d=Q-C; print(p,'u %.2f'%uu,Q.round(2),'le long',round(float(d@a),2),'ecart',round(float(np.linalg.norm(d-(d@a)*a)),2),'dans le repere anneau',(d-(d@a)*a).round(2))
