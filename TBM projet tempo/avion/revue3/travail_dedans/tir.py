# nomme les pieces le long d'un rayon : oeil + direction (vectorise, sans Blender) ; ou pixel d'une vue
import numpy as np, sys, math, json
D=sys.argv[1]; sc=np.load(D+"/scene%s.npz"%("" if sys.argv[2]=="-" else sys.argv[2])); S=sc["S"].astype(float); T=sc["T"]; A=S[T[:,0]]; E1=S[T[:,1]]-A; E2=S[T[:,2]]-A; Ng=np.cross(E1,E2); noms=sc["noms"]; mats=sc["mats"]
def tir(o,d,n=6):
    o=np.array(o,float); d=np.array(d,float); d/=np.linalg.norm(d); q=np.cross(d,E2); de=np.einsum("ij,ij->i",E1,q); de=np.where(np.abs(de)<1e-12,1e-12,de); s=o-A; u=np.einsum("ij,ij->i",s,q)/de; qq=np.cross(s,E1); v=qq@d/de; t=np.einsum("ij,ij->i",E2,qq)/de; k=np.nonzero((u>=0)&(v>=0)&(u+v<=1)&(t>1e-4))[0]; k=k[np.argsort(t[k])][:n]
    for i in k: p=o+d*t[i]; print("     %s [%s] x %.2f y %.2f a %.2f d %.1f%s"%(noms[sc["TO"][i]],mats[sc["TM"][i]],*p,t[i]," (dos)" if Ng[i]@d>0 else ""))
J=json.loads(sys.argv[3])
for v in J:
    W,H=v["W"],v["H"]; d=np.array(v["vers"],float); d/=np.linalg.norm(d); r=np.cross(d,(0,1,0)); r/=np.linalg.norm(r); u=np.cross(r,d); f=.5*W/math.tan(math.radians(v["champ"])/2)
    for x,y in v["px"]: print("  px",x,y); tir(v["oeil"],d+(x+.5-W/2)/f*r-(y+.5-H/2)/f*u)
