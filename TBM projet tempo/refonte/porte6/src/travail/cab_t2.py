import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import cab_faux
import numpy as np, pieces6_cabine as C, peau as K
ME=C._meubles(); D=[]
def croise(c):
    q=np.asarray(c); r=K._croise(np.r_[q,q[:1]],np.r_[q,q[:1]]); n=len(q); return [(round(float(q[i][0]),2),round(float(q[i][1]),2)) for i,t,j,w in r if abs(i-j)>1 and abs(i-j)<n-1]
ME.maille=lambda e,h,p:(print("  contour",len(e),"croise",croise(e)[:4],[croise(x)[:3] for x in h], "dans trous",[bool(ME.dans(np.asarray(x),np.asarray(e)).all()) for x in h]),[])[1]
o=ME.panneau
def pan(*a,**k):
    c=np.asarray(a[1]); print("panneau a %.1f..%.1f y %.1f..%.1f n %d"%(c[:,0].min(),c[:,0].max(),c[:,1].min(),c[:,1].max(),len(c)), "croise",croise(c)[:4]); return o(*a,**k)
ME.panneau=pan
try: C.bas_droit(ME)
except Exception as e: print("ERR",repr(e)[:200])
print("====")
def vrai(e,h,p):
    e=np.asarray(e,float); n=len(e); A,B=e,np.roll(e,-1,0); 
    for i in range(n):
        for j in range(i+2,n):
            if i==0 and j==n-1: continue
            d1,d2=B[i]-A[i],B[j]-A[j]; w=A[j]-A[i]; de=d1[0]*d2[1]-d1[1]*d2[0]
            if abs(de)<1e-12: continue
            t=(w[0]*d2[1]-w[1]*d2[0])/de; u=(w[0]*d1[1]-w[1]*d1[0])/de
            if 0<=t<=1 and 0<=u<=1: print("   VRAI",(A[i]+t*d1).round(3))
    print("n",n,"seg min",np.linalg.norm(B-A,axis=1).min().round(4),"ecart P",ME.ecart(p,e).min().round(3) if len(p) else None); return []
ME.maille=vrai
try: C.bas_droit(ME)
except Exception as e: print("ERR",repr(e)[:200])
