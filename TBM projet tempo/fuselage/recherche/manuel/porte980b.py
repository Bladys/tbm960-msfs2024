import warnings; warnings.filterwarnings('ignore')
from porte980 import rdp, chains
import numpy as np
X0,Y0=142,246
px=lambda a,b:(X0+a/8,Y0+b/8)
# calage sur le contour d'ouverture deja mis a l'echelle (fig 7.3.13): points homologues
H=[((61,300),(4.916,None)),((300,46),(None,.814)),((950,1684),(None,-.211)),((1290,1230),(4.13,None))]
# echelle unique + decalage, moindres carres sur 4 cotes, avec recouvrement libre
from scipy.optimize import least_squares
def T(p,u): return np.array([p[1]-p[0]*(u[0]-X0), p[2]-p[0]*(u[1]-Y0)])
ref=[((61,185),(4.916,.734)),((61,640),(4.916,.381)),((205,1110),(4.817,.017)),((360,1420),(4.755,-.075)),((770,1655),(4.447,-.205)),((1125,1680),(4.204,-.211)),((1250,1570),(4.13,-.167)),((745,190),(4.505,.796)),((1305,590),(4.09,.472)),((480,46),(4.60,.814)),((205,49),(4.835,.814))]
f=lambda p:np.concatenate([T(p,px(*a))-np.array(b) for a,b in ref])
s=least_squares(f,[.0052,4.93,.82],loss='soft_l1',f_scale=.03); p=s.x
print('mm/pt',p[0]*1000,'decalages',p[1:],'residus m'); print(np.round(f(p).reshape(-1,2),3).tolist())
fx=lambda a:p[1]-p[0]*(a-X0); fz=lambda b:p[2]-p[0]*(b-Y0)
for w,fi,s_ in sorted(chains(648,(142,246,318,462),0.25),key=lambda a:(-a[0],min(q[0] for q in a[2]))):
    xs=[q[0] for q in s_]; ys=[q[1] for q in s_]
    if max(max(xs)-min(xs),max(ys)-min(ys))<3: continue
    q=rdp(s_,.35)
    print('gras' if w>.5 else 'fin ',len(q),' '.join(f'({fx(a):.3f},{fz(b):+.3f})' for a,b in q))
