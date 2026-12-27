# Course du verin : photo BAS N101NX (verin sorti) comparee aux stations du verin AVEX rentre (vue de cote)
import numpy as np
from scipy.optimize import least_squares
np.set_printoptions(suppress=True,precision=3,linewidth=170)
o=np.array([270.,40.]); e=3.5
P={'oeil arriere':(1668,138),'corps arriere, bout':(1590,172),'tube or, bout arriere':(1360,265),'tube or, bout avant':(1066,380),'corps avant, bout':(795,487),'nez du presse-etoupe':(748,505),'ecrou, face tige':(240,712),'oeil de tige':(92,752)}
T={'oeil arriere':0,'corps arriere, bout':50,'tube or, bout arriere':216,'tube or, bout avant':409,'corps avant, bout':572,'nez du presse-etoupe':602}
Lr=693.
A=np.array(P['oeil arriere'],float); B=np.array(P['oeil de tige'],float); u=(B-A)/np.linalg.norm(B-A)
s={k:(np.array(v,float)-A)@u for k,v in P.items()}; n=np.array([-u[1],u[0]])
for k,v in P.items(): print('%-26s s %.1f  ecart %.1f px'%(k,s[k],(np.array(v,float)-A)@n))
def f(p,t): return (p[0]*t+p[1])/(p[2]*t+1)
ks=list(T); t=np.array([T[k] for k in ks],float); y=np.array([s[k] for k in ks])
def solve(y,extra=(0,0)):
    r=least_squares(lambda p:f(p,t)-y,[1.8,0,0]); p=r.x
    inv=lambda s0:(s0-p[1])/(p[0]-p[2]*s0)
    Le=inv(s['oeil de tige']+extra[0]); Ln=inv(s['ecrou, face tige']+extra[1])+64
    return p,Le,Ln,f(p,t)-y
p,Le,Ln,r=solve(y); print('param',p,'residus px',r); print('longueur sortie: par oeil %.0f (%.3f Lr), par ecrou %.0f (%.3f Lr)'%(Le,Le/Lr,Ln,Ln/Lr))
rng=np.random.default_rng(1); X=[]
for i in range(400):
    q,a,b,_=solve(y+rng.normal(0,5,len(y)),rng.normal(0,6,2)); X.append((a/Lr,b/Lr))
X=np.array(X); print('dispersion (5 px de lecture sur image x3.5)',X.mean(0),X.std(0))
