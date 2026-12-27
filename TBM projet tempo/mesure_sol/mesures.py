# -*- coding: utf-8 -*-
"""Outils communs : point 3D d'une surface vue a un pixel donne, bord sombre/clair au sous-pixel."""
import numpy as np, cam
SOL=lambda a: -54.0+(np.asarray(a,float)+46.3)*(-.005345)

class Vue:
    def __init__(self,D,p,W,H,J):
        self.D,self.p,self.W,self.H,self.J=D,p,W,H,J; self.X,self.q=D.trace(p,W,H); self.dq=np.array([self.q[7]-p[7],self.q[8]-p[8]]); self.debut=[t[0] for t in D.T]
        self.G=J@np.array([.299,.587,.114])
    def point(self,u,v,dedans=None):
        d=cam.rayon(self.p,[[u,v]])[0]; i,j=int(np.floor(v+self.dq[1])),int(np.floor(u+self.dq[0]))
        if not(0<=i<self.H and 0<=j<self.W): return None,None
        t=int(self.X[i,j,0])
        if t<0: return None,None
        k=int(np.searchsorted(self.debut,t,'right')-1); n=self.D.T[k][3]
        if dedans and not any(z in n for z in dedans): return None,n
        tri=self.D.P[k][t-self.debut[k]].reshape(3,3)/.0254; N=np.cross(tri[1]-tri[0],tri[2]-tri[0]); s=((tri[0]-self.p[:3])@N)/(d@N); return self.p[:3]+d*s,n
    def ech(self,u,v,A=None):
        A=self.G if A is None else A; x,y=np.asarray(u,float)-.5,np.asarray(v,float)-.5; j,i=np.floor(x).astype(int),np.floor(y).astype(int); g,f=x-j,y-i; i=np.clip(i,0,A.shape[0]-2); j=np.clip(j,0,A.shape[1]-2); return (A[i,j]*(1-g)+A[i,j+1]*g)*(1-f)+(A[i+1,j]*(1-g)+A[i+1,j+1]*g)*f
    def bord(self,u0,v0,n,demi=5,larg=1.0,sig=.5,signe=1,A=None):
        """transition le long de la direction n (unitaire) autour de (u0, v0), moyenne sur +-larg pixels le long du bord ; signe +1 : sombre vers clair"""
        n=np.asarray(n,float)/np.linalg.norm(n); t=np.array([-n[1],n[0]]); s=np.arange(-demi,demi+.01,.125); G=np.mean([self.ech(u0+n[0]*s+t[0]*w,v0+n[1]*s+t[1]*w,A) for w in np.linspace(-larg,larg,7)],0); k=int(np.ceil(3*sig/.125)); K=np.exp(-(np.arange(-k,k+1)*.125)**2/(2*sig*sig)); K/=K.sum(); S=np.convolve(np.pad(G,k,mode='edge'),K,'valid'); d=signe*np.gradient(S,.125); m=int(d[4:-4].argmax())+4; a,b,c=d[m-1],d[m],d[m+1]; o=.5*(a-c)/(a-2*b+c) if abs(a-2*b+c)>1e-12 else 0; z=s[m]+np.clip(o,-1,1)*.125; return u0+n[0]*z,v0+n[1]*z,d[m],z
def plan(P,cx=0.,ca=0.,tukey=None):
    """y = c0 + c1 (x - cx) + c2 (a - ca)"""
    A=np.c_[np.ones(len(P)),P[:,0]-cx,P[:,2]-ca]; w=np.ones(len(P))
    for _ in range(1 if tukey is None else 20):
        k=np.linalg.lstsq(A*w[:,None],P[:,1]*w,rcond=None)[0]; e=P[:,1]-A@k
        if tukey is None: break
        t=np.clip(np.abs(e)/tukey,0,1); w=(1-t*t)
    return k,e,w
