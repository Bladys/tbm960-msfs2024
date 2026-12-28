# cale roulis et lacet sur le vol R4 du 25/12 (spoilers + epaisseur d'aile, aileron_effectiveness 1.0) ; sortie cale.json
import sys,json,warnings,numpy as np; warnings.filterwarnings("ignore"); sys.path.insert(0,"enregistreur"); import analyse_sol as a
from scipy.optimize import least_squares
F="enregistreur/essais_jeu/vol_Rays_Reglage_R4_170920.csv"; av,d=a.lit(F); M=[(n,i,j) for n,i,j in a.morceaux(d)]; P={n:{k:v[i:j] for k,v in d.items() if k!="phase"} for n,i,j in M}; O=[n for n,_,_ in M]
print([n for n in O if "roulis" in n or "lacet" in n]); S={}
def colle(noms):
    D={k:np.concatenate([P[n][k] for n in noms]) for k in P[noms[0]]}; t=D["t"]-D["t"][0]; o=np.r_[True,np.diff(t)>1e-4]; return {k:v[o] for k,v in D.items()},t[o]
def simr(z,t,x,ph0):
    La,Lp,c,p0=z; ph=np.empty(len(t)); p=p0; f=ph0; ph[0]=f; pp=np.empty(len(t)); pp[0]=p
    for i in range(1,len(t)):
        h=t[i]-t[i-1]; n=max(1,int(np.ceil(h/.01))); e=h/n
        for _ in range(n): p+=e*(La*x[i-1]+c-Lp*p); f+=e*p
        ph[i]=f; pp[i]=p
    return ph,pp
R={}
for v in (95,125,170):
    D,t=colle(["echelon roulis %d"%v,"relache roulis %d"%v]); ph=-D["roulis"]; x=D["ail"]; q=min((least_squares(lambda z:simr(z,t,x,ph[0])[0]-ph,[s*l*2,l,0,0],x_scale=[1,1,2,2],max_nfev=60) for s in (1,-1) for l in (3.,6.)),key=lambda r:r.cost)
    La,Lp,c,p0=q.x; print("echelon %3d kt ias %.0f  ail %.1f..%.1f deg  accel %.2f deg/s2 par deg  amort %.2f /s (tau %.2f s)  taux par deg %.2f ; rms %.2f deg ; moi_r %.0f"%(v,D["ias"].mean(),x.min(),x.max(),abs(La),Lp,1/Lp,abs(La)/Lp,np.sqrt(np.mean(q.fun**2)),np.median(D["moi_r"]))); R[v]=dict(ias=float(D["ias"].mean()),La=float(abs(La)),Lp=float(Lp))
for n in [n for n in O if n.startswith("roulis droite") or n.startswith("roulis gauche")]:
    D=P[n]; t=D["t"]-D["t"][0]; r=-D["roulis"]; s=np.sign(r[-1]-r[0]); r=r*s; m=np.maximum.accumulate(r); c=lambda y:float(np.interp(y,m,t)); k=t<4
    print("%-20s ias %.0f..%.0f  roulis %.0f -> %.0f en %.2f s ; manche %.2f..%.2f ; ail %.1f..%.1f ; -30/+30 %.2f s ; 60 deg depuis le depart %.2f s ; taux aux 50 deg %.1f"%(n,D["ias"][0],D["ias"][-1],r[0],r.max(),t[-1],D["manche_x"].min(),D["manche_x"].max(),D["ail"].min(),D["ail"].max(),c(30)-c(-30),c(r[0]+60)-c(r[0]+1),20/(c(r[0]+60)-c(r[0]+40))))
# lacet : beta'' ; 2 etats (r, b) : b' = -r - Yb b + ... ; r' = Nd*u + Nb*b - Nr*r
def simy(z,t,u):
    Nd,Nb,Nr,Yb,c=z; b=np.zeros(len(t)); r=0.; y=0.
    for i in range(1,len(t)):
        h=t[i]-t[i-1]; n=max(1,int(np.ceil(h/.01))); e=h/n
        for _ in range(n): r+=e*(Nd*u[i-1]+Nb*y-Nr*r+c); y+=e*(-r-Yb*y)
        b[i]=y
    return b
for v in (95,125,170):
    D,t=colle(["echelon lacet %d"%v,"relache lacet %d"%v]); k=t<7; b=D["beta"]-D["beta"][0]; u=D["gouv_dir"]-D["gouv_dir"][0]; t2=t[k]
    q=min((least_squares(lambda z:simy(z,t2,u[k])-b[k],[s*w*w*.4,w*w,1,.3,0],x_scale=[1,2,1,.5,1],max_nfev=50) for s in (1,-1) for w in (1.5,2.5)),key=lambda r:r.cost); Nd,Nb,Nr,Yb,c=q.x; w=np.sqrt(max(Nb+Nr*Yb,1e-6)); z=(Nr+Yb)/2/w
    print("lacet %3d kt ias %.0f gouverne %.1f deg  accel %.2f deg/s2 par deg  girouette %.2f  amort %.2f  Yb %.2f -> periode %.1f s, amortissement %.2f ; rms %.2f deg ; moi_y %.0f"%(v,D["ias"].mean(),np.ptp(u),abs(Nd),Nb,Nr,Yb,2*np.pi/w,z,np.sqrt(np.mean(q.fun**2)),np.median(D["moi_y"]))); S[v]=dict(ias=float(D["ias"].mean()),Nd=float(abs(Nd)),Nb=float(Nb),Nr=float(Nr),Yb=float(Yb))
json.dump(dict(roulis=R,lacet=S),open("refonte/retours_copie8/vol/cale.json","w"),indent=1)
