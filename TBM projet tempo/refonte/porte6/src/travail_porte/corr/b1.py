import sys; from com import *; sys.path.insert(0,C+"neuf")
for f in (T+"refonte/porte6/src/travail_porte/mailles.pkl",C+"mailles.pkl"):
    D=pickle.load(open(f,"rb"))
    for n in ("PP_GARNITURE_BAS","PP_JOINT_GLACE","PP_PLACARD"):
        m=K.Maille(*D[n]); tr=m.triangles(); from collections import Counter; tg=Counter(np.repeat(m.T,np.where(m.F[:,3]>=0,2,1)))
        g=np.cross(m.V[tr[:,1]]-m.V[tr[:,0]],m.V[tr[:,2]]-m.V[tr[:,0]]); a=np.linalg.norm(g,axis=1); c=(g[:,None]/np.maximum(a,1e-15)[:,None,None]*m.N[tr]).sum(2)
        A=np.degrees(np.arccos(np.clip(c.min(1),-1,1))); u=m.UV[tr]; ua=abs((u[:,1,0]-u[:,0,0])*(u[:,2,1]-u[:,0,1])-(u[:,1,1]-u[:,0,1])*(u[:,2,0]-u[:,0,0])); de=np.sqrt(ua/np.maximum(a*25.4**2,1e-9)); o=np.argsort(de); w=np.cumsum(a[o])/a.sum(); print(n,m.nb,dict(tg),"A>45:",(A>45).sum(),"densite 2/98 pondere aire",de[o][np.searchsorted(w,[.02,.98])].round(3), "aire par etiq",)
        if n!="PP_GARNITURE_BAS":
            i=np.flatnonzero(A>45); print("   ",m.V[tr[i]].mean(1).round(1)[:6].tolist(),A[i][:6].round())
