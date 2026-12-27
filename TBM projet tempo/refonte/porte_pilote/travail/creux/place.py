# place libre derriere la paroi : distance a chaque piece, le long de la normale rentrante
import sys; NPZ=sys.argv[1]; sys.argv=["x",NPZ,"x","0"]; exec(open("coupe_pm.py",encoding="utf8").read().split('if __name__')[0])
D=np.load(NPZ)
def rayon(V,T,o,d):
    a,b,c=V[T[:,0]],V[T[:,1]],V[T[:,2]]; e1,e2=b-a,c-a; h=np.cross(d,e2); de=(e1*h).sum(1); de=np.where(np.abs(de)<1e-12,1e-12,de); s=o-a; u=(s*h).sum(1)/de; q=np.cross(s,e1); v=(q@d)/de; t=(e2*q).sum(1)/de; k=(u>=0)&(v>=0)&(u+v<=1)&(t>.001); return t[k].min() if k.any() else np.inf
for q0 in (-1.5,-.5,.5,1.95,3.4,4.5,5.5):
  for d0 in (-2.5,-2.1,-1.7,-1.3):
    p,f=pt_paroi(q0,d0); n=C.gradient(lambda P:paroi_m(P,REL(P)),p[None],.03)[0]; n/=np.linalg.norm(n); R={}
    for k in D.files:
        if k.endswith("|V") and "GARNITURE" not in k and (k.startswith("PP_") or "VITRE_P" in k): t=rayon(D[k],D[k[:-1]+"T"],p,-n); R[k[:-2]]=t
    R=sorted(R.items(),key=lambda x:x[1])[:4]; print("q %.2f d %.2f w %.2f"%(q0,d0,REL(p[None])[4][0]),p.round(2),[(a,round(float(b),2)) for a,b in R if b<5])
