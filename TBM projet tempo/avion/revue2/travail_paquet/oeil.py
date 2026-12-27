import os,sys,re; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from g import *
from scipy.spatial import cKDTree
S=SRC.replace("attachments/Rays/","")
t=open(S+"common/config/cameras.cfg",encoding='utf-8').read()
m=re.search(r"(?im)^\s*eyepoint\s*=\s*([^;\n]+)",t); print("eyepoint",m.group(1) if m else None)
z,x,y=[float(v) for v in m.group(1).split(",")[:3]]
E=np.array([-x*12,y*12,(z+3.609)*12]); print("oeil (x gauche, y haut, a nez) en pouces",E.round(2))
g=G(SRC+"TBM960_Fuselage/model/TBM960_FUSELAGE_LOD0.gltf")
T=[];N=[]
for i,n in enumerate(g.g['nodes']):
    if 'mesh' not in n: continue
    M=g.monde(i)
    for p in g.g['meshes'][n['mesh']]['primitives']:
        P=g.acc(p['attributes']['POSITION']).astype(float); Q=(np.c_[P,np.ones(len(P))]@M.T)[:,:3]/IN
        I=g.acc(p['indices']).reshape(-1,3).astype(int); T.append(Q[I]); N+= [(n['name'],g.g['materials'][p['material']]['name'])]*len(I)
T=np.concatenate(T); N=np.array(N,dtype=object); print("triangles",len(T))
def rayon(O,D):
    A,B,C=T[:,0],T[:,1],T[:,2]; e1,e2=B-A,C-A; h=np.cross(D,e2); a=(e1*h).sum(1); ok=np.abs(a)>1e-12; f=np.where(ok,1/np.where(ok,a,1),0)
    s=O-A; u=f*(s*h).sum(1); q=np.cross(s,e1); v=f*(q@D); d=f*(e2*q).sum(1)
    k=ok&(u>=0)&(v>=0)&(u+v<=1)&(d>1e-3); j=np.where(k)[0]; j=j[np.argsort(d[j])]
    return [(d[i].round(1),N[i][0],N[i][1]) for i in j[:3]]
for nom,D in(("avant",(0,0,1)),("avant -10",(0,-np.sin(np.radians(10)),np.cos(np.radians(10)))),("arriere",(0,0,-1)),("gauche",(1,0,0)),("droite",(-1,0,0)),("haut",(0,1,0)),("bas",(0,-1,0))):
    print(nom,rayon(E,np.array(D,float)))
P=T.reshape(-1,3); k=cKDTree(P); d,i=k.query(E,k=6); print("plus proches sommets",[(round(a,2),N[j//3][0],P[j].round(1).tolist()) for a,j in zip(d,i)])
