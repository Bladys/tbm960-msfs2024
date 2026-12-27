import sys; from perce2 import *
def ech(V,F,n=9000):
    a,b,c=V[F[:,0]],V[F[:,1]],V[F[:,2]]; A=np.linalg.norm(np.cross(b-a,c-a),axis=1)/2; k=np.random.default_rng(1).choice(len(F),n,p=A/A.sum()); r=np.random.default_rng(2).random((n,2)); g=r.sum(1)>1; r[g]=1-r[g]; return a[k]+(b-a)[k]*r[:,:1]+(c-a)[k]*r[:,1:]
if __name__=="__main__":
  for n in ("PP_HABILLAGE_CLAIR","PP_HABILLAGE_GRIS","PP_BORDS_EMBRASURE","PP_GARNITURE_BAS","PP_CAISSON"):
      if n+"|v" not in z.files: print(n,"absent"); continue
      P=ech(z[n+"|v"],z[n+"|t"],5000); X=place(P); print("==",n,"d %.2f..%.2f e %.2f..%.2f"%(X[:,2].min(),X[:,2].max(),X[:,1].min(),X[:,1].max()))
      for u0 in np.arange(0,7,.5):
          g=(X[:,0]>=u0)&(X[:,0]<u0+.5)&(np.abs(X[:,1])<2.0)
          if g.sum()<20: continue
          l=[]
          for d0 in (-.6,-1.0,-1.4,-1.8,-2.2,-2.6,-3.0,-3.5,-4.0,-4.6):
              h=g&(np.abs(X[:,2]-d0)<.12)
              if h.sum()>2: q=X[h,1]; q=q[q>(q.max()-.35)] if n!="PP_BORDS_EMBRASURE" else q[q<(q.min()+.35)]; l.append("%.1f:%.2f"%(d0,np.median(q)))
          print("  U%.1f "%u0," ".join(l))
