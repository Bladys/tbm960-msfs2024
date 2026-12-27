import sys; sys.dont_write_bytecode=True
sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/volet")
from calage_n910 import *
c=np.load(O+"cam_n910.npz")["c"]
def ray(u,v):
    f=np.exp(c[6]); x,y=u-W/2,v-H/2; r=np.hypot(x,y); th=r/f
    for _ in range(20): th=(r/f)/(1+c[7]*th*th)
    d=np.array([np.sin(th)*x/r,np.sin(th)*y/r,np.cos(th)])@Ro.from_rotvec(c[3:6]).as_matrix(); return c[:3],d
def sur(u,v,deg=34.):
    C,D=ray(u,v); M=np.linalg.inv(G.tourne_volet(deg)); C=G.applique(M,C); D=M[:3,:3]@D
    g=lambda t:(p:=C+t*D)[1]-G.y_haut(min(max(p[0],29.7),203.),p[2]); ts=np.linspace(100,500,400); vv=np.array([g(t) for t in ts]); k=np.nonzero(vv[:-1]*vv[1:]<0)[0]
    if not len(k): return None
    a,b=ts[k[0]],ts[k[0]+1]
    for _ in range(40):
        m=.5*(a+b)
        if g(a)*g(m)<=0: b=m
        else: a=m
    return C+a*D
for n,(u,v) in {"BF coin int":(484.3,506.3),"langue coin":(477.0,486.3),"langue mi":(480.5,493.),"encoche":(473.3,486.6),"BF ext":(112.8,448.6),"BF milieu":(300,479.0),"BF 200":(200,465.5)}.items():
    p=sur(u,v)
    if p is None: print(n,"rien"); continue
    R=G.RAIL_I if u>300 else G.RAIL_E; q=R.sht(p); print("%-12s x %.2f a %.2f  s %.0f h %.0f t %.0f"%(n,p[0],p[2],*q), "distance %.0f in"%np.linalg.norm(G.applique(G.tourne_volet(34.),p)-c[:3]))
