import sansbl, sys, numpy as np
import pieces_fus_porte_pilote as M
M.trous_(); F=M.F; n="PP_PENE_AR"; T=M._REP[n]; R=np.linalg.inv(T); v0=dict(M.MV.PENES[n])
for yy in (-.12,-.2,-.28):
  for an in (40.5,33.,30.,27.):
    v=dict(v0,y=yy,angle=an); M.MV.PENES[n]=v
    V=np.asarray(M.doigt(v).v)+(0,v["y"],0); W=(np.c_[V,np.ones(len(V))]@M.rep_pene(n).T)[:,:3]; o,y=M.MV.axe_pene(v); r=[]
    for k in (0,.5,1):
        Q=F.applique(F.matrice(o,o+y,v["angle"]*k),W); q=(np.c_[Q,np.ones(len(Q))]@R.T)[:,:3]; f=M.f_haut(Q,1); s=q[:,2]<-.3; r+=[float(x) for x in (f[s].max().round(2),q[:,2].min().round(2),q[:,2].max().round(2),q[:,1].min().round(2),q[:,1].max().round(2))]
    print(yy,an,r)
