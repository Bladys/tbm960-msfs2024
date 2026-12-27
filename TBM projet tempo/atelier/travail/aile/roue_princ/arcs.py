# -*- coding: utf-8 -*-
import sys, math, numpy as np
sys.dont_write_bytecode=True
sys.path.insert(0,sys.argv[1])
from vecteur import *
def chaines(S,tol=.004,cosmin=.9):
    cle=lambda q:(int(round(q[0]/tol)),int(round(q[1]/tol))); d={}
    for i,s in enumerate(S):
        for e in (0,-1): d.setdefault(cle(s[e]),[]).append((i,e))
    libre=[True]*len(S); C=[]
    def vois(q):
        k=cle(q); return [w for dx in(-1,0,1) for dy in(-1,0,1) for w in d.get((k[0]+dx,k[1]+dy),[])]
    for i in range(len(S)):
        if not libre[i]: continue
        libre[i]=False; ch=list(S[i])
        for bout in (1,0):
            while True:
                q=ch[-1] if bout else ch[0]; q2=ch[-2] if bout else ch[1]; dq=q-q2; n=np.hypot(*dq); best=None
                for j,e in vois(q):
                    if not libre[j]: continue
                    s=S[j] if e==0 else S[j][::-1]; ds=s[1]-s[0]; m=np.hypot(*ds); co=1 if n<1e-9 or m<1e-9 else (dq@ds)/n/m
                    if co>cosmin and (best is None or co>best[0]): best=(co,j,s)
                if best is None: break
                libre[best[1]]=False; ch=ch+list(best[2][1:]) if bout else list(best[2][1:][::-1])+ch
        C.append(np.array(ch))
    return C
def cercle(P):
    x,y=P.T; A=np.c_[2*x,2*y,np.ones(len(x))]; c,*_=np.linalg.lstsq(A,x*x+y*y,rcond=None); r=math.sqrt(max(c[2]+c[0]**2+c[1]**2,0)); return c[0],c[1],r,float(np.sqrt(np.mean((np.hypot(x-c[0],y-c[1])-r)**2)))
def arcs(nom,emax=.02,lmin=.4,u0=None,v0=None,rmin=.15,rmax=8):
    out=[]
    for c in chaines(traits(nom,u0,v0)):
        s=np.r_[0,np.cumsum(np.hypot(*np.diff(c,axis=0).T))]
        if s[-1]<lmin or len(c)<5: continue
        t=np.linspace(0,s[-1],max(16,int(s[-1]/.05))); P=np.c_[np.interp(t,s,c[:,0]),np.interp(t,s,c[:,1])]; a,b,r,e=cercle(P)
        if e<emax and rmin<r<rmax:
            g=np.degrees(np.unwrap(np.arctan2(P[:,1]-b,P[:,0]-a))); out.append((r,a,b,e,s[-1],g[0],g[-1]))
    return out
if __name__=='__main__':
    for nom in sys.argv[2:]:
        print('==',nom,' r, centre u, centre v, z=-v/1.4142 vers l\'observateur, ecart, longueur, angles')
        for q in sorted(arcs(nom),key=lambda q:-q[0]): print('  r %6.3f  u %7.3f  v %7.3f  z %6.3f  e %.3f  L %5.2f  %6.0f %6.0f'%(q[0],q[1],q[2],-q[2]/math.sqrt(2),q[3],q[4],q[5],q[6]))
