import sys, time; sys.dont_write_bytecode=True
import numpy as np, haut, bas, porte, conges, noyau
t=time.time(); haut.tout(); bas.tout(); print("haut bas %.1f"%(time.time()-t)); N=porte.paroi_gauche(); print("gauche %.1f"%(time.time()-t), N.P.shape, N.tris, np.isnan(N.P).sum())
pm=conges.nap("COQ_PLAFOND","pb_M"); a=N.f(np.linspace(.05,1.95,9),np.array([7.]))[:,0]; b=pm.f(np.linspace(.05,1.95,9),np.array([7.]))[:,0]; print("couture commune, ecart (po)", np.abs(a-b).max(1).round(4))
P=N.P; e=np.linalg.norm(np.diff(P,axis=1),axis=2); print("pas V mini %.3f"%e.min(), "a", np.unravel_index(e.argmin(),e.shape), "U", N.U[np.unravel_index(e.argmin(),e.shape)[0]])
