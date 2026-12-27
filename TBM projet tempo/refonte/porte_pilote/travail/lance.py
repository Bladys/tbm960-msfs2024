# trace la surface exacte de la garniture haute depuis un oeil : ombrage diffus, sans Blender.  lance.py <sortie.png> <n>
import sys; SORT=sys.argv[1]; NN=int(sys.argv[2])
exec(open("H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte_pilote/travail/charge.py").read())
from PIL import Image
if len(sys.argv)>9: pass
trous_()
def vue(o,c,larg,W,H,f):
    o=np.array(o,float); z=np.array(c,float)-o; z/=np.linalg.norm(z); x=np.cross(z,[0,1,0]); x/=np.linalg.norm(x); y=np.cross(x,z)
    u,v=np.meshgrid((np.arange(W)+.5)/W-.5,.5-(np.arange(H)+.5)/H); D=z+larg*(u[...,None]*x+v[...,None]*H/W*y); D=D.reshape(-1,3); D/=np.linalg.norm(D,axis=1)[:,None]
    t=np.full(len(D),3.0); viv=np.ones(len(D),bool); hit=np.zeros(len(D),bool)
    for _ in range(110):
        i=np.nonzero(viv)[0]
        if not len(i): break
        g=f(o+t[i,None]*D[i]); h=g<.002; hit[i[h]]=True; viv[i[h]]=False; j=i[~h]; t[j]+=np.clip(g[~h]*.6,.004,.5); viv[j[t[j]>32]]=False
    P=o+t[:,None]*D; N=np.zeros_like(P); i=np.nonzero(hit)[0]
    for k in range(3): e=np.zeros(3); e[k]=.012; N[i,k]=f(P[i]+e)-f(P[i]-e)
    N[i]/=np.linalg.norm(N[i],axis=1)[:,None]; L=np.array([-.75,.35,.35]); L/=np.linalg.norm(L); s=np.where(hit,60+180*np.clip(N@L,0,1),20); ze=np.where(hit,255*((N@np.array([.3,.8,.5])*14)%1>.5),20)
    return s.reshape(H,W),ze.reshape(H,W)
E=(12.76,21.94,-142.34)
a,b=vue(E,(20.0,20.5,-127.5),.46,NN,int(NN*.78),f_haut)
Image.fromarray(np.hstack([a,b]).astype(np.uint8)).save(SORT)
g=np.stack(np.meshgrid(np.arange(16,24,.12),np.arange(16,27,.12),np.arange(-137,-120,.12),indexing="ij"),-1).reshape(-1,3); r=REL(g); k=(bosse_pm(g,r)>.9*PM_H)&(np.abs(f_haut(g))<.08); c=g[k].mean(0); print("centre",c.round(2),k.sum())
a,b=vue(E,c,.22,NN,int(NN*.8),f_haut); a2,b2=vue((11.4,25.2,-135),c,.45,NN,int(NN*.8),f_haut)
Image.fromarray(np.vstack([np.hstack([a,b]),np.hstack([a2,b2])]).astype(np.uint8)).save(SORT[:-4]+"_pres.png")
