import sys, numpy as np; sys.argv=["x","aucune"]; exec(open("refonte/retours_copie8/porte/apercu_n.py",encoding="utf8").read().split('if v=="photo"')[0])
# combien de points de PP_FERRURES_PORTE se voient depuis les deux sieges et la porte ouverte ? tir de rayons vers les sommets des morceaux 22, 29, 33
G=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]); e1=P[:,1]-P[:,0]; e2=P[:,2]-P[:,0]
for nom,x in (("22",(22.8,7.48,-115.88)),("29",(23.12,10.25,-145.04)),("33",(23.28,13.19,-145.96)),("0",(19.92,24.43,-132.26))):
    for o in ((12.6,22.3,-142.5),(-12.6,22.3,-142.5),(-9,24,-139),(0,12,-125),(5,20,-165)):
        o=np.array(o,float); vv_=np.array(x)-o; D_=np.linalg.norm(vv_); vv_/=D_; h=np.cross(vv_,e2); q=(e1*h).sum(1); q=np.where(abs(q)<1e-12,1e-12,q); s=o-P[:,0]; u=(s*h).sum(1)/q; w=np.cross(s,e1); vv=(w@vv_)/q; z=(e2*w).sum(1)/q; k=np.flatnonzero((u>=0)&(vv>=0)&(u+vv<=1)&(z>1)&(z<D_-.02)&(G@vv_<0)); print(nom,o,"VU" if not len(k) else "cache par une face a %.2f po devant"%(D_-z[k].min()))
