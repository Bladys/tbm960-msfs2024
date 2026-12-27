# cotes de la chape reelle, dans le repere de la platine (x ext, v haut, w avant) : cylindre R a quatre plats (x = xc +- xf, v = vc +- vf), fente de demi-largeur s
import sys, io, contextlib; sys.dont_write_bytecode=True; sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/travail/verin/outils")
with contextlib.redirect_stdout(io.StringIO()): import tri_platine as T, repere_anneau as A
import numpy as np
from scipy.optimize import least_squares
R3=np.stack([T.x,T.v,T.w]); g=lambda q: A.glob(T.o+np.asarray(q,float)@R3)
# trous : (vue, pixel, face)   face : x = xc + e*xf (dehors) ou xc + e*s (dedans)
H=[("rh1",(118.3,565.0),-1,0),("lh3",(876.1,364.6),-1,0),("rh2",(202.9,331.1),1,0),("rh2",(212.3,354.1),-1,1),("lh4",(735.3,174.1),1,0),("lh1",(678.7,438.7),1,0),("rh3",(194.4,417.8),1,0)]
# aretes des plats : (vue, pixel, sorte, signes)  'X' : bord d'un plat lateral (x = xc+ex*xf, v = vc+ev*hx) ; 'V' : bord d'un plat haut ou bas (v = vc+ev*vf, x = xc+ex*hv)
E=[("rh1",(111.5,553.2),"X",-1,1),("rh1",(140.1,551.7),"X",-1,1),("rh1",(145,573.7),"X",-1,-1),("rh1",(112.5,577.0),"X",-1,-1),("rh1",(110.1,542.8),"V",-1,1),("rh1",(145.6,540.0),"V",-1,1),("rh1",(116.1,532.8),"V",1,1),("rh1",(154,528.6),"V",1,1),
   ("lh1",(675,432.5),"X",1,1),("lh1",(675,447.8),"X",1,-1),("lh1",(665,413.8),"V",-1,1)]
# fente : bords interieurs des oreilles vus dans lh4 (bord haut : v = vc + hs)
F=[("lh4",(705,150.1),-1),("lh4",(730,136.6),-1),("lh4",(716.8,177.4),1),("lh4",(748.4,159.6),1)]
n=len(E)+len(F)
def f(p,brut=False):
    xc,vc,wc,R,xf,vf,s=p[:7]; w=p[7:]; r=[]
    for v,uv,e,d in H: r+=list(A.pj(v,g((xc+e*(s if d else xf),vc,wc)),False)[0]-uv)
    hx,hv=np.sqrt(max(R*R-xf*xf,1e-4)),np.sqrt(max(R*R-vf*vf,1e-4))
    for i,(v,uv,k,ex,ev) in enumerate(E): q=(xc+ex*xf,vc+ev*hx,w[i]) if k=="X" else (xc+ex*hv,vc+ev*vf,w[i]); r+=list(A.pj(v,g(q),False)[0]-uv)
    for i,(v,uv,e) in enumerate(F): r+=list(A.pj(v,g((xc+e*s,vc+np.sqrt(max(min(R*R-s*s,vf*vf),1e-4)),w[len(E)+i])),False)[0]-uv)
    return np.array(r)
s=least_squares(f,np.r_[.69,-1.1,-2.8,1.05,.85,.9,.5,np.full(n,-2.2)],loss="soft_l1",f_scale=1.5); p=s.x; r=f(p).reshape(-1,2); print("xc %.2f vc %.2f wc %.2f | R %.2f plats lateraux %.2f plats haut/bas %.2f fente %.2f"%tuple(p[:7])); print("w",np.round(p[7:],2))
print("ecarts px",[(a[0],round(float(np.hypot(*e)),1)) for a,e in zip(H+E+F,r)])
