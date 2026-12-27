import sansbl, sys, numpy as np
import pieces_fus_porte_pilote as M
M.trous_(); F=M.F; n="PP_PENE_AR"; T=M._REP[n]; R=np.linalg.inv(T); v0=dict(M.MV.PENES[n])
for yy,an,c in ((-.34,24.,-.03),):
    v=dict(v0,y=yy,angle=an,coude=(0.,c)); M.MV.PENES[n]=v
    V=np.asarray(M.doigt(v).v)+(0,v["y"],0); W=(np.c_[V,np.ones(len(V))]@M.rep_pene(n).T)[:,:3]; o,y=M.MV.axe_pene(v)
    for k in (0,.25,.5,.75,1):
        Q=F.applique(F.matrice(o,o+y,v["angle"]*k),W); q=(np.c_[Q,np.ones(len(Q))]@R.T)[:,:3]; f=M.f_haut(Q,1); s=q[:,2]<-.3; b=q[:,2]<-.70
        print(yy,an,c,k,"f",float(f[s].max().round(2)),"z",q[:,2].min().round(2),q[:,2].max().round(2),"y",q[:,1].min().round(2),q[:,1].max().round(2),"| sous -.70 : x",q[b,0].min().round(2),q[b,0].max().round(2),"y",q[b,1].min().round(2),q[b,1].max().round(2))
x=np.linspace(-1.04,1.04,9)
for y_ in (-.37,.08,.12,.16,.2): print(y_,[(z,float(M.f_haut(np.array([(T@[a,y_,z,1])[:3] for a in x]),1).max().round(2))) for z in (-.75,-.8,-1.0,-1.05,-1.1,-1.15,-1.2)])
