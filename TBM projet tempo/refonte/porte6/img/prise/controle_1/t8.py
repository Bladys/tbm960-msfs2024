from m import *
import sys
sys.path.insert(0,T+"refonte/porte6/src"); import peau as K
# coupes en travers de la face cabine : pour chaque abscisse, lancer des rayons suivant la normale de S depuis la cabine
o=a["PP_GARNITURE_HAUT"]; P,F=weld(o["V"],o["F"])
tris=[]
for f in F:
    for k in range(1,len(f)-1): tris.append((f[0],f[k],f[k+1]))
tris=np.array(tris); V0=P[tris[:,0]]; E1=P[tris[:,1]]-V0; E2=P[tris[:,2]]-V0
def ray(o_,d_):
    p=np.cross(d_,E2); det=(E1*p).sum(1); ok=np.abs(det)>1e-12; inv=np.where(ok,1/np.where(ok,det,1),0); t_=o_-V0; u=(t_*p).sum(1)*inv; q=np.cross(t_,E1); v=(q@d_)*inv; t=(E2*q).sum(1)*inv
    h=ok&(u>=-1e-7)&(v>=-1e-7)&(u+v<=1+1e-7)&(t>0)
    return t[h].min() if h.any() else None
c=K.C("vitre_porte"); ds=np.arange(-40,61,2.0)
absc=[320,340,355,365,380,395,414,430,445,460,475,490,505,520]
res={}
for L in absc:
    q0=c.a(np.array([L]))[0]; n=c.normale(np.array([L]))[0]
    q=q0+n*(ds[:,None]/25.4); S=K.point(q)*25.4; M=K.normale(q)
    e=[]
    for s,m_ in zip(S,M):
        t=ray(s+m_*60,-m_); e.append(np.nan if t is None else 60-t)
    res[L]=np.array(e)
    print("abs %3d "%L+" ".join("." if np.isnan(x) else "%.1f"%x for x in res[L]))
print("d:",ds.astype(int).tolist())
