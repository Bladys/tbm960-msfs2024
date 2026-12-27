import json, numpy as np
W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/"
CAMS=json.load(open(W+'src/photos_fus.json'))['cameras']
class Cam:
    def __init__(s,nom):
        c=CAMS[nom] if isinstance(nom,str) else nom; s.f=c['f']; s.R=np.array(c['R']); s.pos=np.array(c['pos']); s.k1=c['k1']; s.w=c['w']; s.h=c['h']
    def proj(s,P):
        P=np.atleast_2d(np.asarray(P,float)); X=(P-s.pos)@s.R.T; u=X[:,:2]/X[:,2:3]; r2=(u**2).sum(1,keepdims=True); u=u*(1+s.k1*r2); return np.stack([s.w/2+s.f*u[:,0],s.h/2+s.f*u[:,1]],1)
    def dir(s,uv):
        uv=np.atleast_2d(np.asarray(uv,float)); d=(uv-[s.w/2,s.h/2])/s.f; u=d.copy()
        for _ in range(30): u=d/(1+s.k1*(u**2).sum(1,keepdims=True))
        v=np.c_[u,np.ones(len(u))]@s.R; return v/np.linalg.norm(v,axis=1,keepdims=True)
    def sur_x(s,uv,X):                      # intersection avec le plan x = X (pouces)
        d=s.dir(uv); t=(np.asarray(X,float)-s.pos[0])/d[:,0]; return s.pos+d*t[:,None]
    def sur_f(s,uv,f,n=40):                 # intersection avec la surface x = f(y,a)
        d=s.dir(uv); X=np.full(len(d),f(np.zeros(len(d)),np.zeros(len(d))))
        for _ in range(n):
            t=(X-s.pos[0])/d[:,0]; P=s.pos+d*t[:,None]; X=f(P[:,1],P[:,2])
        return P
arm=lambda a:(43.25-np.asarray(a,float))*.0254
