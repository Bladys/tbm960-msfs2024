# calage d'une camera interieure sur une photo : positions, angles, focale, par moindres carres sur des courbes connues
import sys, math, json
sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fus3/cabine/src")
import numpy as np
import surface_fuselage as S, cotes_fuselage as F, tolerie as T
D=math.pi/180
def cam(p):
    x,y,a,yaw,pit,rol,f=p[:7]
    # repere camera : regarde vers -a (arriere) si yaw=0 ; X image vers la gauche avion negative (x<0 a gauche de l'image)
    z=np.array([0,0,-1.0]); r=np.array([1.0,0,0]); u=np.array([0,1.0,0])       # vers l'arriere : la gauche de l'avion (x>0) est a droite de l'image
    def R(v,k,t):
        k=k/np.linalg.norm(k); return v*math.cos(t)+np.cross(k,v)*math.sin(t)+k*(k@v)*(1-math.cos(t))
    for t,k in ((yaw,u),):
        z,r=R(z,k,t),R(r,k,t)
    k=r.copy(); z,u=R(z,k,pit),R(u,k,pit); k=z.copy(); r,u=R(r,k,rol),R(u,k,rol)
    return np.array([x,y,a]),r,u,z,f
def proj(p,P,c,avant=False):
    o,r,u,z,f=cam(p); q=np.asarray(P,float)-o
    if avant: q=q*np.array([-1,1,-1])                                        # regarde vers l'avant : on tourne la scene de 180 degres autour de y
    w=np.maximum(q@z,1e-3); return np.stack([c[0]+f*(q@r)/w, c[1]-f*(q@u)/w],1)
def dist(Q,C):
    A,B=C[:-1],C[1:]; d=B-A; l=(d**2).sum(1)+1e-9; t=np.clip(((Q[:,None]-A)*d).sum(2)/l,0,1); e=Q[:,None]-(A+t[...,None]*d); i=np.linalg.norm(e,axis=2).argmin(1); return e[np.arange(len(Q)),i]
def lm(fun,p,ech,n=60):
    p=np.array(p,float); l=1e-2; r=fun(p); c=(r**2).sum()
    for _ in range(n):
        J=np.stack([(fun(p+np.eye(len(p))[i]*ech[i])-r)/ech[i] for i in range(len(p))],1); H=J.T@J; g=J.T@r
        for _ in range(8):
            s=np.linalg.solve(H+l*np.diag(np.diag(H)+1e-12),-g); q=p+s; r2=fun(q); c2=(r2**2).sum()
            if c2<c: p,r,c=q,r2,c2; l*=.4; break
            l*=3
        else: break
    return p,r
