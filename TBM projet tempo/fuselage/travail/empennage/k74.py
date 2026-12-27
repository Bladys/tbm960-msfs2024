# k74.py : bilan des trois photos pour une loi (n1, a0, b0, n0, dw) : ecarts en px, ramenés à la médiane de chaque photo
import numpy as np
import k70
from k66 import contour,J,E,cam
from k70 import coque_p,res,CD
import io,contextlib
with contextlib.redirect_stdout(io.StringIO()):
    import k72,k73
def bilan(p,dx=(5.5,-3.0)):
    e=res(np.r_[p,dx],True); print("N2PD derriere : contour",e[0].round(1).tolist()); print("                joint  ",e[1].round(1).tolist())
    for n,m,sg,th in (("ri",k72,1,np.radians(np.arange(-181,-120,1.5))),("ds",k73,1,np.radians(np.arange(120,181.5,1.5)))):
        C=contour(n,lambda T,A:coque_p(T,A,p),np.arange(-394,-366,1.0),th); d={aa:np.polyval(m.f,u*m.K)-v*m.K for aa,t,u,v in C}; b=np.median([d[k] for k in d if -379<=k<=-371]); print(n," ".join("%d:%.1f"%(k,d[k]-b) for k in (-371,-374,-377,-380,-382,-384,-386,-387,-388,-390,-392,-394) if k in d))
if __name__=="__main__":
    for p in ((2.25,-377,-392,2.25,0),(4.6,-376.5,-394.5,2.2,.25),(4.2,-376.5,-394.5,2.25,.35),(5.0,-377.5,-394,2.3,.3)): print(p); bilan(p)
