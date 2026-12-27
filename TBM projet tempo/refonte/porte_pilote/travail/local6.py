import sansbl, sys, numpy as np
import pieces_fus_porte_pilote as M
M.trous_(); R=M._REP["PP_PENE_AR"]; K=M.K; f=lambda v:np.round(v,2).tolist()
print("fente",f(R[:3,3]),"z",f(R[:3,2]))
# section de l'habillage devant la fente, dans le repere de la fente
for s in (55.6,56.2,56.84,57.5,58.1):
    h=M.habit(np.array([s]))[0]; q,w,_=M.au([s]); P=K.point(np.repeat(q,10,0)+h[:,:1]*w,h[:,1]); L=(np.c_[P,np.ones(10)]@np.linalg.inv(R).T)[:,:3]; print(s,[f(v) for v in L[:8]])
print("doigt bout dans la fente", )
d=M.doigt(M.MV.PENES["PP_PENE_AR"]); V=np.asarray(d.v)+(0,M.MV.PENES["PP_PENE_AR"]["y"],0); W=(np.c_[V,np.ones(len(V))]@(np.linalg.inv(R)@M.rep_pene("PP_PENE_AR")).T)[:,:3]; k=W[:,2]>-.1; print(f(W[k].min(0)),f(W[k].max(0)))
