import sys,pickle,numpy as np; Q="H:/TBM 980/TBM 960/TBM projet tempo/refonte/retours_copie6/porte/"; sys.path[:0]=[Q+"src6"]
import pieces6_prise as PR; from scipy.spatial import cKDTree
M=pickle.load(open("H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/img/prise/controle_3/meca.pkl","rb"))
e=PR.ebrasement(); rng=np.random.default_rng(1)
def sem(V,t,d=.06):
    T=np.asarray(V)[np.asarray(t)]; a=np.linalg.norm(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]),axis=1)/2; k=np.repeat(np.arange(len(T)),np.ceil(a/d**2).astype(int)); r1,r2=np.sqrt(rng.random(len(k)))[:,None],rng.random(len(k))[:,None]; return (1-r1)*T[k,0]+r1*(1-r2)*T[k,1]+r1*r2*T[k,2]
s=sem(e.V,e.triangles()); x=s; s=s[(s[:,2]>-133)&(s[:,2]<-120)&(s[:,1]>14)]; t=cKDTree(s)
for n,o in (M.items() if isinstance(M,dict) else [(o["nom"],o) for o in M]):
    V=np.asarray(o["v"]); T=np.asarray(o["t"] if "t" in o else o["tv"]); p=sem(V,T,.1)
    if len(p): d=t.query(p)[0]; 
    if len(p) and d.min()<1.2: print(n,"%.1f mm"%(d.min()*25.4),p[d.argmin()].round(1))
