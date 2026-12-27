import sansbl, sys, numpy as np
import pieces_fus_porte_pilote as M
T=M.trous_()
for n,v in M.MV.PENES.items():
    d=M.doigt(v); V=np.asarray(d.v,float); print(n,v,"coins propres",V.min(0).round(2),V.max(0).round(2))
    q=V if abs(V).max()<5 else (np.c_[V,np.ones(len(V))]@np.linalg.inv(M.rep_pene(n)).T)[:,:3]; w=np.c_[q+(0,v["y"],0),np.ones(len(V))]@(np.linalg.inv(M._REP[n])@M.rep_pene(n)).T; print("   dans la fente",w.min(0).round(2)[:3],w.max(0).round(2)[:3], M.FENTES[n])
