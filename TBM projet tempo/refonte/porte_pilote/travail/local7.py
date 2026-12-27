import sansbl, sys, numpy as np
import pieces_fus_porte_pilote as M
M.trous_(); F=M.F
for n,v in M.MV.PENES.items():
    V=np.asarray(M.doigt(v).v)+(0,v["y"],0); W=(np.c_[V,np.ones(len(V))]@M.rep_pene(n).T)[:,:3]; o,y=M.MV.axe_pene(v); R=np.linalg.inv(M._REP[n])
    for k in (0,.5,1):
        Q=F.applique(F.matrice(o,o+y,v["angle"]*k),W); q=(np.c_[Q,np.ones(len(Q))]@R.T)[:,:3]; print(n,k,q.min(0).round(2),q.max(0).round(2),M.FENTES[n][0][:3])
R=M._REP["PP_PENE_AR"]; z=np.arange(-3,.2,.05)      # epaisseur du montant derriere la fente, sans la fente
for x in (-1.,-.4,.2,1.):
    for y in (-.38,0,.38):
        P=(R@[x,y,0,1])[:3]+z[:,None]*R[:3,2]; g=M.f_haut(P,1); print((x,y),"plein de",z[g<0].min().round(2) if (g<0).any() else None,end="  ")
print()
