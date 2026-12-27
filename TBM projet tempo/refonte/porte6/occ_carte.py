# profondeur sous/hors de l'occulteur, vue par la camera : occ_carte.py <sortie.png> o t champ [occ.npy]
import sys,numpy as np; sys.path.insert(0,"refonte/avion/src"); import gltf_np as G; from PIL import Image
S,o,t,fov=sys.argv[1],np.array(eval(sys.argv[2])),np.array(eval(sys.argv[3])),float(sys.argv[4]); OC=np.load(sys.argv[5] if len(sys.argv)>5 else "refonte/retours_copie6/occ.npy")
P="cockpit_d/integration/final/projet/model/TBM960_%s_LOD0.gltf"; W,H=600,475
f=t-o; f/=np.linalg.norm(f); r=np.cross(f,[0,1,0]); r/=np.linalg.norm(r); h=np.cross(r,f)
V=[]; C=[]
for m in ("FUSELAGE","PORTES","CABINE","COCKPIT"):
    for n,ik,mat,X,I in G.Modele(P%m).morceaux():
        if n.startswith("TBM960_COL") or "OCCULT" in n or "COLLISION" in n or "VITRE" in n or "invisible" in str(mat.get("extensions","")) or mat.get("alphaMode")=="BLEND" or "decal" in str(mat.get("extensions","")): continue
        V.append(X[I]); C.append(np.full(len(I),hash(mat["name"])%997))
V=np.vstack(V); q=V-o; z=q@f; g=(z>.03).all(1); V,z,q=V[g],z[g],q[g]; u=((q@r)/z/fov+1)*W/2; w=(1-(q@h)/z/fov*W/H)*H/2
N=np.cross(V[:,1]-V[:,0],V[:,2]-V[:,0]); L=((N*(V[:,0]-o)).sum(1)<0)&(u.max(1)>0)&(u.min(1)<W)&(w.max(1)>0)&(w.min(1)<H); V,u,w,z,N=V[L],u[L],w[L],z[L],N[L]
Z=np.full((H,W),1e9); Id=np.full((H,W),-1)
for i in range(len(V)):
    a0,a1,b0,b1=max(0,int(u[i].min())),min(W,int(u[i].max())+2),max(0,int(w[i].min())),min(H,int(w[i].max())+2)
    if a0>=a1 or b0>=b1: continue
    x,y=np.meshgrid(np.arange(a0,a1),np.arange(b0,b1)); (p0,p1,p2),(s0,s1,s2)=u[i],w[i]; d=(p1-p0)*(s2-s0)-(p2-p0)*(s1-s0)
    if abs(d)<1e-9: continue
    A=((x-p0)*(s2-s0)-(p2-p0)*(y-s0))/d; B=((p1-p0)*(y-s0)-(x-p0)*(s1-s0))/d; k=(A>=0)&(B>=0)&(A+B<=1); zz=1/((1-A-B)/z[i,0]+A/z[i,1]+B/z[i,2]+1e-12); k&=zz<Z[b0:b1,a0:a1]; Z[b0:b1,a0:a1][k]=zz[k]; Id[b0:b1,a0:a1][k]=i
x,y=np.meshgrid(np.arange(W),np.arange(H)); D=f+r*((x/W*2-1)*fov)[...,None]+h*((1-y/H*2)*fov*H/W)[...,None]; Pt=o+D*Z[...,None]
def dist(p,T):   # distance signee point/triangles (plan le plus proche), normales dehors
    a,b,c=T[:,0],T[:,1],T[:,2]; out=np.full(len(p),9.); sg=np.ones(len(p))
    n=np.cross(b-a,c-a); n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-20
    for i in range(len(T)):
        v=p-a[i]; e1,e2=b[i]-a[i],c[i]-a[i]; d11,d12,d22=e1@e1,e1@e2,e2@e2; q1,q2=v@e1,v@e2; de=d11*d22-d12*d12
        if de<1e-14: continue
        s=(d22*q1-d12*q2)/de; t_=(d11*q2-d12*q1)/de; k=(s>=0)&(t_>=0)&(s+t_<=1); h_=v@n[i]; m=k&(np.abs(h_)<np.abs(out)); out[m]=h_[m]
    return out
ok=Id>=0; p=Pt[ok]; d=dist(p,OC); im=np.zeros((H,W,3),np.uint8); nn=N[Id[ok]]; nn/=np.linalg.norm(nn,axis=1,keepdims=True); sh=.45+.55*np.abs((nn*(-D[ok]/np.linalg.norm(D[ok],axis=1,keepdims=True))).sum(1))
c=np.where((d>0)[:,None],np.array([[120,230,235]]),np.array([[110,85,55]])); c=np.where((np.abs(d)<.004)[:,None],np.array([[240,60,60]]),c); im[ok]=(c*sh[:,None]).astype(np.uint8); Image.fromarray(im).resize((1200,950),0).save(S)
print("dehors %.1f %%"%(100*(d>0).mean()),"quantiles mm",(np.quantile(d,[.01,.1,.5,.9,.99])*1e3).round())
