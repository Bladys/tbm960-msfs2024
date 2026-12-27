# invbl.py : point d'une surface parametree f(p, q) -> H vu sous un pixel de la vue arriere (Newton)
from zbl import *
def inv(f,uv,p0,q0,n=25):
    uv=np.atleast_2d(np.asarray(uv,float)); p=np.full(len(uv),float(p0)); q=np.full(len(uv),float(q0)); e=.05
    for _ in range(n):
        A=px(f(p,q)); J=np.stack([(px(f(p+e,q))-A)/e,(px(f(p,q+e))-A)/e],-1)+np.eye(2)*1e-6; d=np.einsum("nij,nj->ni",np.linalg.inv(J),uv-A); p=p+np.clip(d[:,0],-6,6); q=q+np.clip(d[:,1],-3,3)
    P=f(p,q); return np.c_[p,q],P,np.linalg.norm(px(P)-uv,axis=1)
def gouv(c,g="QUEUE_PROFONDEUR_G",s=1): return lambda x,a: bouge(np.stack([s*x,M.y_plan(x,a,c),a],-1),g)
if __name__=="__main__":
    for n,uv,x0,a0,c in (("tab bout int avant/BF",[(3633.3,1619.6),(3660.6,1647)],12,-394,1),("vis dessus",[(3652,1619.3),(3694,1623.3),(3736.4,1627),(3778.5,1630.7)],8,-393,1),("tab bout ext",[(2665,1527.7),(2665,1540)],64,-390,1)):
        r=inv(gouv(c),uv,x0,a0); print(n,"x",np.round(r[0][:,0],2),"a",np.round(r[0][:,1],2),"tab a",np.round(M.ligne_tab_prof(r[0][:,0]),2),"BF",np.round(M.bf_plan(r[0][:,0]),2),"ecart px",np.round(r[2],2))
