import sys,time; sys.path[:0]=["refonte/porte6/src","refonte/avion/src/fuselage"]; import numpy as np, pieces6_porte8 as Q
t=time.time(); m,P,A=Q.accoudoir(); print("accoudoir",m.V.shape,len(m.F),round(time.time()-t,1)); o=Q.pied(A); print("pied",[(round(a,1),round(x,2)) for a,x in zip(A[::8],o[::8,0])])
print("tirette",Q.repere_tirette().round(3).tolist()); v=Q.vide_poche(); print("poche",len(v.F)); t=time.time(); g=Q.garniture_bas(); print("garniture",g.V.shape,len(g.F),round(time.time()-t,1)); print(Q.trait_pied().V.shape,Q.coupe_basse().V.shape)
np.savez("refonte/retours_copie8/porte/essai.npz",**{k+n:getattr(x,k) for n,x in (("a",m),("g",g)) for k in ("V","N","F")},Ta=m.T.astype(str),Tg=g.T.astype(str))
