import sys, io, contextlib; sys.dont_write_bytecode=True; sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/travail/verin/outils")
with contextlib.redirect_stdout(io.StringIO()): import tri_platine as T, repere_anneau as A
import numpy as np
from scipy.optimize import least_squares
R3=np.stack([T.x,T.v,T.w]); g=lambda q: A.glob(T.o+np.asarray(q,float)@R3); XC,VC=.83,-1.13; th=np.linspace(0,2*np.pi,73)
def sil(v,uv,r0=.9):
    """point de silhouette d'un corps rond d'axe w : rend w et le rayon apparent (le point le plus pres de la camera tangente)"""
    C=T.R if False else None; cc=(A.loc(A.centre(v))-T.o)@R3.T
    def f(p):
        w,r=p; # point tangent : normale perpendiculaire a la ligne de vue
        d=np.array([cc[0]-XC,cc[1]-VC]); L=np.hypot(*d); a0=np.arctan2(d[1],d[0]); b=np.arccos(np.clip(r/L,-1,1)); best=None
        for s in (1,-1):
            q=(XC+r*np.cos(a0+s*b),VC+r*np.sin(a0+s*b),w); e=A.pj(v,g(q),False)[0]-uv
            if best is None or np.hypot(*e)<np.hypot(*best): best=e
        return best
    s=least_squares(f,[-2.0,r0]); return np.round(s.x,2),round(float(np.hypot(*s.fun)),1)
for n,v,uv in (("dessus corps","rh1",(154,528.6)),("dessus corps","rh2",(224.3,323.7)),("col dessus","rh2",(240.3,328.9)),("cone milieu","rh2",(232,326.5)),("col","rh1",(170,534)),("dessous","rh1",(150,577)),("dessous col","rh1",(166,567)),("dessus","lh3",(850.2,333.3)),("dessus","lh3",(835,333.5)),("cone","lh3",(826,331.8)),("dessous cone","lh3",(822,379)),("dessous","lh3",(829.8,386.9)),("lh1 haut","lh1",(652,413.7)),("lh1 bas","lh1",(660,448.5)),("lh1 col bas","lh1",(646,444.5)),("rh3 bas","rh3",(212,432))): print("%-12s %s"%(n,v),sil(v,np.array(uv)))
def en_w(v,uv,x,y):
    s=least_squares(lambda p:A.pj(v,g((x,y,p[0])),False)[0]-uv,[-2.5]); return round(float(s.x[0]),2),np.round(s.fun,1)
for n,v,uv,x,y in (("bout","lh3",(906.1,367.6),XC-.6,VC),("bout","rh1",(98.3,556.3),XC-.6,VC),("bout oreille ext","rh2",(188,337.1),XC+.7,VC),("bout oreille int","rh2",(196,358.8),XC-.7,VC),("bout ext","lh1",(690.8,435.8),XC+.7,VC),("fond de fente","lh4",(702.5,157),XC,VC+.8),("bout du plat","rh1",(148.8,562.9),XC-.81,VC),("bout du plat haut","rh1",(154,530),XC,VC+.83)): print("%-18s %s"%(n,v),en_w(v,np.array(uv),x,y))
