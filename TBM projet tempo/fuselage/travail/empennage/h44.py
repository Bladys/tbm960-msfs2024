import numpy as np, json
from sansblender import E
import p2, zbl
J=json.load(open("cams.json"))["cameras"]
def cam(n):
    c=J[n]; R=np.array(c["R"]); pos=np.array(c["pos"]); f=c["f"]; c0=np.array([c["w"]/2,c["h"]/2])
    def px(P): X=(np.atleast_2d(np.asarray(P,float))-pos)@R.T; return c0+f*X[:,:2]/X[:,2:]
    return px
def inv(px,uv,y0,a0,n=30):
    uv=np.atleast_2d(np.asarray(uv,float)); y=np.full(len(uv),float(y0)); a=np.full(len(uv),float(a0)); e=.05; f=lambda y,a:E.coque(E.th_y(y,a),a)
    for _ in range(n):
        A=px(f(y,a)); Jc=np.stack([(px(f(y+e,a))-A)/e,(px(f(y,a+e))-A)/e],-1)+np.eye(2)*1e-6; d=np.einsum("nij,nj->ni",np.linalg.inv(Jc),uv-A); y=y+np.clip(d[:,0],-1,1); a=a+np.clip(d[:,1],-2,2); y=np.clip(y,14,24)
    return y,a,np.linalg.norm(px(f(y,a))-uv,axis=1)
V=np.array([(16.98,-380.15),(17.2,-382.2),(17.5,-384.6),(17.7,-385.45)]); PV=E.coque(E.th_y(V[:,0],V[:,1]),V[:,1],.05)
nx=lambda t:[(2560+(640+x/995*200)*.96,1960+(310+y/995*200)*.96) for x,y in t]
D={"bl":(cam("bl"),[(3747,1697),(3762.3,1691),(3778.2,1686),(3784.5,1681.5)],[(3750,1692),(3750,1698),(3750,1705),(3752.5,1710.5),(3757,1714.5),(3763,1717),(3768,1719.8),(3773,1720.5),(3780,1719),(3786,1715.3),(3790,1711)]),
   "p2":(cam("p2"),[(3353.5,1323),(3381,1320.2),(3411,1315.8),(3422,1313)],[(3375.5,1317),(3376.5,1325),(3384,1320),(3392,1321.5),(3400,1323.2),(3409,1325),(3412,1337),(3419,1337)]),
   "nx":(cam("nx"),nx([(410,337),(572,322),(765,300),(833,280)]),nx([(325,325),(440,340),(500,357),(580,390),(640,418),(690,435),(750,452),(820,462),(860,453),(890,435),(905,415)]))}
for k,(px,vs,ed) in (D.items() if __name__=="__main__" else ()):
    vs=np.array(vs); ed=np.array(ed); m=px(PV); o=vs-m; print(k,"ecart des vis (px)",o.round(1).tolist())
    t=(ed-vs[0])@(vs[-1]-vs[0])/((vs[-1]-vs[0])@(vs[-1]-vs[0])); s=(vs-vs[0])@(vs[-1]-vs[0])/((vs[-1]-vs[0])@(vs[-1]-vs[0])); of=np.stack([np.interp(t,s,o[:,0]),np.interp(t,s,o[:,1])],1); y,a,r=inv(px,ed-of,16.8,-383)
    for q,yy,aa,rr in zip(ed,y,a,r): print("    px %s -> a %.2f y %.2f (reste %.2f)"%(q.round(1),aa,yy,rr))
