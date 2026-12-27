import sansbl, sys, collections
import pieces_fus_porte_pilote as M, finitions
c=collections.Counter()
for f in (M.accoudoir,) if hasattr(M,"accoudoir") else (): 
    r=f(); r=r if isinstance(r,list) else [r]
    for o in r: c.update(set(o["p"].m))
print("constantes", {k:getattr(M,k) for k in dir(M) if k.isupper() and isinstance(getattr(M,k),str)}); print(c, [k for k in c if k not in finitions.F])
