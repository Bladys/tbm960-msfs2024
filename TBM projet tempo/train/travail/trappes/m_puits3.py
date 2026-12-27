import sys; sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/travail/trappes")
from puits import *
np.set_printoptions(precision=2,suppress=True)
q=Z["q"]; FR=list(Z["FR"]); N=list(Z["N"]); X=q[66:66+3*len(N)].reshape(-1,3); sd=Z["sd"]
def uv(c,p,deg=None):
    M=np.linalg.inv(K.m_porte(c,K.ouverture(c) if deg is None else deg)); o=K._pt(M,p); return np.array([K.x_charniere(o[2])-c*o[0],o[1]-K.y_ventre(float(np.clip(o[2],-98,-30))),o[2]])
for n,p,s in zip(N,X,sd):
    a,b=uv(1,p),uv(-1,p); print("%-6s %s +- %s | G u v a %s | D u v a %s"%(n,p.round(2),s.round(2),a.round(2),b.round(2)))
