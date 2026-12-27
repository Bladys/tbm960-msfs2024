import sansbl, sys, numpy as np
import pieces_fus_porte_pilote as M
M.trous_(); F=M.F; n="PP_PENE_AR"; v=M.MV.PENES[n]; T=M._REP[n]; R=np.linalg.inv(T)
V=np.asarray(M.doigt(v).v)+(0,v["y"],0); W=(np.c_[V,np.ones(len(V))]@M.rep_pene(n).T)[:,:3]; o,y=M.MV.axe_pene(v)
for k in (0,.25,.5,.75,1):
    Q=F.applique(F.matrice(o,o+y,v["angle"]*k),W); q=(np.c_[Q,np.ones(len(Q))]@R.T)[:,:3]; f=M.f_haut(Q,1); i=q[:,2].argmin(); j=f[q[:,2]<-.3].argmax(); w=np.nonzero(q[:,2]<-.3)[0][j]
    print(k,"zmin",q[i].round(2),"f",f[i].round(2),"| f max sous -.3 :",f[w].round(2),"en",q[w].round(2), "| pt haut",q[q[:,2].argmax()].round(2))
print("epaisseur : f selon (y,z)"); 
for y_ in (-.38,-.2,0,.2,.38): print(y_,[float(M.f_haut(np.array([(T@[x,y_,z,1])[:3] for x in (-1.02,0,1.02)]),1).max().round(2)) for z in (-.8,-.9,-1.,-1.1,-1.2,-1.3)])
