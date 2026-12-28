# prevoit roulis et lacet pour plusieurs reglages, d'apres le vol R4 (modele couple derapage / lacet / roulis cale sur nos echelons). Tout est CALCULE, a mesurer en vol.
import sys,json,warnings,numpy as np; warnings.filterwarnings("ignore"); sys.path.insert(0,"enregistreur"); import analyse_sol as a
from scipy.optimize import least_squares
F="enregistreur/essais_jeu/vol_Rays_Reglage_R4_170920.csv"; av,d=a.lit(F); P={n:{k:v[i:j] for k,v in d.items() if k!="phase"} for n,i,j in a.morceaux(d)}
def colle(noms):
    D={k:np.concatenate([P[n][k] for n in noms]) for k in P[noms[0]]}; t=D["t"]-D["t"][0]; o=np.r_[True,np.diff(t)>1e-4]; return {k:v[o] for k,v in D.items()},t[o]
I0=(10173.-7500,19269.-16200)      # part du chargement (1000 lb de carburant) mesuree dans le vol
# modele : b' = y0 b + y1 r + y2 phi ; r' = n0 b + n1 r + n2 u + n3 p ; p' = l0 b + l1 p + l2 x + l3 r   (phi, r, p en deg ; u direction en deg ; x aileron en deg)
def sim(z,t,x,u,x0,c=None):
    y0,y1,y2,n0,n1,n2,n3,l0,l1,l2,l3=z[:11]; cb,cr,cp=(0,0,0) if c is None else c
    A=np.array([[y0,y1,0,y2],[n0,n1,n3,0],[l0,l3,l1,0],[0,0,1,0]]); X=np.empty((len(t),4)); X[0]=x0; s=np.array(x0,float)
    for i in range(1,len(t)):
        h=t[i]-t[i-1]; f=np.array([cb,n2*u[i-1]+cr,l2*x[i-1]+cp,0]); k1=A@s+f; f2=np.array([cb,n2*u[i]+cr,l2*x[i]+cp,0]); k2=A@(s+h*k1)+f2; s=s+h*(k1+k2)/2; X[i]=s
    return X
MOD={}
def cale():
    for v in (95,125,170):
        E=[]
        for g in ("roulis","lacet"):
            D,t=colle(["echelon %s %d"%(g,v),"relache %s %d"%(g,v)]); k=t<6; D={q:w[k] for q,w in D.items()}; t=t[k]; ph=-D["roulis"]; b=D["beta"]; p=np.gradient(ph,t); r=np.gradient(np.unwrap(D["cap"],period=360),t); E.append((t,D["ail"]-D["ail"][0],D["gouv_dir"]-D["gouv_dir"][0],b,r,p,ph))
        def res(z):
            o=[]
            for i,(t,x,u,b,r,p,ph) in enumerate(E):
                X=sim(z,t,x,u,(b[0],r[:3].mean(),p[:3].mean(),ph[0]),z[11+3*i:14+3*i]); o+=[(X[:,0]-b)/.3,(X[:,3]-ph)/.6,(X[:,1]-r)/.8]
            return np.concatenate(o)
        best=None
        for sx in (1,-1):
            for su in (1,-1):
                for sl in (2,-2):
                    z0=np.r_[-.1,-1,5/max(v,1)*10*.1,4*(v/125)**2,-.9,su*1.2,0,sl,-6,sx*12,.5,np.zeros(6)]
                    q=least_squares(res,z0,x_scale=np.r_[.3,.3,.2,3,1,1,.1,2,3,8,1,np.ones(6)],max_nfev=14)
                    if best is None or q.cost<best.cost: best=q
        q=least_squares(res,best.x,x_scale=np.r_[.3,.3,.2,3,1,1,.1,2,3,8,1,np.ones(6)],max_nfev=40); z=q.x; MOD[v]=[float(w) for w in z[:11]]; n=len(q.fun)
        o=q.fun; print("%d kt : ecart moyen (derapage, inclinaison, cap/s ponderes) %.2f"%(v,np.sqrt(np.mean(o**2))),np.round(z[:11],2))
    json.dump(MOD,open("refonte/retours_copie8/vol/modele.json","w"))
if __name__=="__main__": cale()
