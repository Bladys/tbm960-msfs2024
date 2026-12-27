# carte.py x0 x1 y0 y1 s0 s1 [pas] : objets presents dans une boite (x, y, s), avec leur etendue dedans ; echantillonne les triangles
import sys, numpy as np
def charge(f):
    Z=np.load(f); return {n:(Z["v_"+n],Z["t_"+n],g) for n,g,o in Z["noms"]}
def points(v,t,pas=.35):
    P=v[t]; A=P[:,1]-P[:,0]; B=P[:,2]-P[:,0]; l=np.maximum(np.linalg.norm(A,axis=1),np.maximum(np.linalg.norm(B,axis=1),np.linalg.norm(A-B,axis=1))); out=[v]
    n=np.clip(np.ceil(l/pas).astype(int),1,60)
    for k in np.unique(n):
        if k==1: continue
        i,j=np.meshgrid(np.arange(k+1),np.arange(k+1)); g=(i+j)<=k; u=(i[g]/k)[None,:,None]; w=(j[g]/k)[None,:,None]; q=n==k; out.append((P[q,0][:,None]+A[q][:,None]*u+B[q][:,None]*w).reshape(-1,3))
    return np.vstack(out)
if __name__=="__main__":
    f=sys.argv[1]; b=[float(x) for x in sys.argv[2:8]]; O=charge(f)
    for n,(v,t,g) in O.items():
        P=points(v,t); s=-3.85-P[:,2]; q=(P[:,0]>=b[0])&(P[:,0]<=b[1])&(P[:,1]>=b[2])&(P[:,1]<=b[3])&(s>=b[4])&(s<=b[5])
        if q.any(): R=np.c_[P[q,:2],s[q]]; a,c=R.min(0),R.max(0); print("%-22s %-10s x %6.2f %6.2f  y %6.2f %6.2f  s %6.2f %6.2f  (%d)"%(n,g,a[0],c[0],a[1],c[1],a[2],c[2],q.sum()))
