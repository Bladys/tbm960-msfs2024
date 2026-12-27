exec(open("H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte_pilote/travail/c10.py").read().split("print(")[0])
Y=np.arange(5.0,8.2,.05); AA=np.arange(-126.8,-122.8,.05); g=np.stack(np.meshgrid(Y,AA,np.arange(23.2,24.0,.01),indexing="ij"),-1).reshape(-1,3); f=f_bas(g[:,[2,0,1]],1).reshape(len(Y),len(AA),-1)<=0; XS=23.2+.01*f.argmax(2)
from scipy.interpolate import RegularGridInterpolator as RI
xs=RI((Y,AA),XS,bounds_error=False,fill_value=99)
EY=dict(photo=(12.76,21.94,-142.34),j1=(11.4,25.2,-135),haut=(11.4,27,-138),bas=(11.4,23,-132),pres=(13,22,-130))
rng=np.random.default_rng(1)
def essai(r0,r1,dy,t0,t1,ring,hr,hb,n=700,da=0):
    R=np.sqrt(rng.uniform(r0*r0,r1*r1,n)); t=rng.uniform(t0,t1,n)*RAD; y=6.10+dy+R*np.sin(t); a=-124.80+da+R*np.cos(t); P=np.stack([xs(np.c_[y,a])-.012,y,a],1); o=[]
    for k,e in EY.items():
        D=np.array(e)-P; D/=np.linalg.norm(D,axis=1)[:,None]; s=np.arange(.02,4,.02); Q=P[:,None]+s[None,:,None]*D[:,None]; q=Q.reshape(-1,3); rr=np.hypot(q[:,1]-6.11,q[:,2]+124.83); z=23.655-q[:,0]
        an=((rr<ring)&(z<hr)).reshape(n,-1).any(1); bo=((rr<.565)&(z<hb)).reshape(n,-1).any(1); k2=z<3; ga=np.zeros(len(q),bool); near=(q[:,1]<13); ga[near]=np.minimum(f_haut(q[near],1),f_bas(q[near],1))<-.004; ga=ga.reshape(n,-1); ga[:,:3]=False; ga=ga.any(1)
        o.append("%s %d%%(b%d t%d g%d)"%(k,100*(an|bo|ga).mean(),100*an.mean(),100*bo.mean(),100*ga.mean()))
    return " ".join(o)
for c in ((1.10,1.66,0,-7.5,162,.87,.092,.16),(1.02,1.50,0,-7.5,162,.78,.05,.13),(1.02,1.50,-.12,-7.5,162,.78,.05,.13),(1.02,1.46,-.2,-7.5,175,.74,.04,.12),(1.02,1.46,-.25,20,190,.74,.04,.12)): print(c,essai(*c),flush=True)
