# superpose mes aretes visibles aux traits Parker redresses ; ecarts en pouces
import sys, math, numpy as np
sys.dont_write_bytecode=True
S='C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/roue_princ/'; sys.path.insert(0,S)
from vecteur import traits
from scipy.spatial import cKDTree
from PIL import Image, ImageDraw
def dense(L,pas=.02):
    out=[]
    for q in L:
        for a,b in zip(q,q[1:]): n=max(1,int(np.hypot(*(b-a))/pas)); out.append(a+(b-a)*np.linspace(0,1,n+1)[:,None])
    return np.concatenate(out)
def compare(nom,vue,npy,rmax,rot=False,ppi=150,garde=None):
    L=traits(vue); G=dense(L); G=G[np.hypot(G[:,0],G[:,1])<rmax+1.2]; P=np.load(S+'mes/'+npy); tG=cKDTree(G); best=None
    XYZ=P[:,2:]
    def uv(t): c,s=math.cos(math.radians(t)),math.sin(math.radians(t)); x=XYZ[:,0]*c-XYZ[:,1]*s; y=XYZ[:,0]*s+XYZ[:,1]*c; return np.c_[x,y-math.sqrt(2)*XYZ[:,2]]
    for t in (np.arange(-20,20,1.) if rot else (0,)):
        Q=uv(t)
        for dv in np.arange(-6,6.01,.1):
            d,_=tG.query(Q[::9]+(0,dv)); m=np.minimum(d,.15).mean()
            if best is None or m<best[0]: best=(m,t,0,dv)
    m,t,du,dv=best
    for pas in (.05,.02,.01):
        for _ in range(3):
            for tt in ((t-20*pas,t-10*pas,t,t+10*pas,t+20*pas) if rot else (0,)):
                Q=uv(tt)[::3]
                for a in (-2,-1,0,1,2):
                    for b in (-2,-1,0,1,2):
                        d,_=tG.query(Q+(du+a*pas,dv+b*pas)); q=np.minimum(d,.15).mean()
                        if q<m: m,t0,u0,v0=q,tt,du+a*pas,dv+b*pas; best=(m,t0,u0,v0)
            m,t,du,dv=best
    Q=uv(t)+(du,dv); d,_=tG.query(Q); g=G[np.hypot(G[:,0],G[:,1]-0)<rmax]; e,_=cKDTree(Q).query(g)
    print('%-10s rot %.1f du %.2f dv %.2f | mes aretes -> dessin : mediane %.3f, 75%% %.3f, 90%% %.3f, part sous .05 : %d%% | dessin -> mes aretes : mediane %.3f, 75%% %.3f, part sous .05 : %d%%'%(nom,t,du,dv,np.median(d),np.percentile(d,75),np.percentile(d,90),100*(d<.05).mean(),np.median(e),np.percentile(e,75),100*(e<.05).mean()))
    f=(-rmax-.3,rmax+.3); W=int((f[1]-f[0])*ppi); im=Image.new('RGB',(W,W),'white'); dr=ImageDraw.Draw(im); X=lambda u:(u-f[0])*ppi; Y=lambda v:(f[1]-v)*ppi
    for q in L: dr.line([(X(a),Y(b)) for a,b in q],fill=(150,150,150),width=3)
    for (a,b),k in zip(Q,d): x,y=X(a),Y(b); c=(0,140,0) if k<.05 else (230,120,0) if k<.10 else (225,0,0); dr.ellipse([x-1.6,y-1.6,x+1.6,y+1.6],fill=c)
    im.save(S+'vues/ecart_%s.png'%nom); return Q,d
if __name__=='__main__':
    compare('jante_ext','roue_frein','l_ext.npy',5.0); compare('jante_int','roue_fus','l_int.npy',5.0); compare('disque','frein_disque','l_disque.npy',5.0,rot=True); compare('frein','frein_corps','l_frein.npy',5.6)
