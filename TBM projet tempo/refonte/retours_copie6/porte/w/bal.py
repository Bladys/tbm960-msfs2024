# volume balaye par tout ce que PORTE_PILOTE anime, vu de la cabine : x minimal par case (y,a)
import sys,numpy as np; sys.path.insert(0,"refonte/avion/src"); import gltf_np as G; rng=np.random.default_rng(1)
P="cockpit_d/integration/final/projet/model/TBM960_%s_LOD0.gltf"; M=G.Modele(P%"PORTES"); fin=5.3333
def sem(T,d=.12):
    a=np.linalg.norm(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]),axis=1)/2; k=np.repeat(np.arange(len(T)),np.maximum(1,np.ceil(a/d**2)).astype(int)); r=np.sqrt(rng.random(len(k)))[:,None]; s=rng.random(len(k))[:,None]; return (1-r)*T[k,0]+r*(1-s)*T[k,1]+r*s*T[k,2]
y0,a0,dc=-14,-129,.25; ny,na=int(18/dc),int(15/dc); out={}; S=[]
ts=np.linspace(0,1,81)
fixe=None
for t in ts:
    for n,k,mat,X,I in M.morceaux({"PORTE_PILOTE":t*fin}):
        T=X[I]/.0254; g=((T.max(1)>[14,y0,a0])&(T.min(1)<[32,4,-114])).all(1)
        if g.any(): q=sem(T[g]); S.append((n,t,q))
base={}
for n,t,q in S:
    if t==0: base.setdefault(n,[]).append(q)
mob=set()
for n,t,q in S:
    if t>0 and n in base:
        if abs(q.min(0)-np.concatenate(base[n]).min(0)).max()>.3: mob.add(n)
print("mobiles",mob,"fixes",set(base)-mob)
def carte(sel,ts_):
    m=np.full((ny,na),99.); w=np.zeros((ny,na),int)-1
    for n,t,q in S:
        if not sel(n) or not ts_(t): continue
        i=((q[:,1]-y0)/dc).astype(int); j=((q[:,2]-a0)/dc).astype(int); k=(i>=0)&(i<ny)&(j>=0)&(j<na)&(q[:,0]>12); np.minimum.at(m,(i[k],j[k]),q[k,0])
    return m
A=carte(lambda n:n in mob,lambda t:True); F=carte(lambda n:n in mob,lambda t:t==0); mpb=carte(lambda n:n.startswith("MP"),lambda t:True)
np.savez(__file__.replace("bal.py","bal.npz"),A=A,F=F,mp=mpb)
def imp(m,t):
    print(t); print("y\\a  "+" ".join("%6.1f"%(a0+(j+.5)*dc) for j in range(0,na,4)))
    for i in range(ny-1,-1,-3): print("%5.1f"%(y0+(i+.5)*dc)," ".join("%6.2f"%m[max(0,i-2):i+1,max(0,j-2):j+2].min() if m[max(0,i-2):i+1,max(0,j-2):j+2].min()<90 else "   .  " for j in range(0,na,4)))
imp(A,"balaye tous"); imp(mpb,"balaye marchepied"); imp(F,"ferme")
# pieces fixes et siege
R={}
for m in ("PORTES","FUSELAGE","CABINE","COCKPIT"):
    for n,k,mat,X,I in G.Modele(P%m).morceaux():
        if m=="PORTES" and n in mob or "COLLI" in mat["name"]: continue
        T=X[I]/.0254; g=((T.max(1)>[12,y0,a0])&(T.min(1)<[25,4,-114])).all(1)
        if g.any(): q=sem(T[g]); q=q[(q[:,0]>12)&(q[:,0]<26)&(q[:,1]>y0)&(q[:,1]<4)&(q[:,2]>a0)&(q[:,2]<-114)]; R[n+"/"+mat["name"].replace("TBM960_","")]=q
np.savez(__file__.replace("bal.py","fixe.npz"),**{k.replace("/","|"):v for k,v in R.items()})
for k,q in R.items():
    if len(q): print(k,len(q),q.min(0).round(1),q.max(0).round(1))
