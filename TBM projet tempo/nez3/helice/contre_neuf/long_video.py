"""la video peut-elle departager une longueur de cone de 25,8 et de 26,95 in ? on impose L/R et on compare la qualite de l'ajustement"""
import sys,io,contextlib; sys.dont_write_bytecode=True
import numpy as np
W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/"
sys.argv=["x",W+"relecture_nez/helice_contre"]; src=open(W+"cone/ajuste.py").read().split("best=None")[0]; exec(src)
p0=np.load(W+"cone/fit.npy"); NR=300
def essai(LR,p):
    l=np.log(LR); idx=[i for i in range(len(p)) if i!=7]
    f=lambda x: res(np.insert(x,7,l)); best=None
    for k in range(3):
        x=p[idx].copy() if best is None else best.x
        r=least_squares(f,x,loss='soft_l1',f_scale=1.5,max_nfev=300); best=r if best is None or r.cost<best.cost else best
    return best.cost,np.insert(best.x,7,l)
r=least_squares(res,p0,loss='soft_l1',f_scale=1.5,max_nfev=300); print("libre : cout %.2f L/R %.3f f %.0f"%(r.cost,np.exp(r.x[7]),np.exp(r.x[0]))); q=r.x; ref=q
for seq in ((2.50,2.44),(2.60,2.64,2.68,2.717,2.76,2.80)):
    p=ref
    for LR in seq:
        c,p=essai(LR,p); h,b,tp,v,e=res(p,True); print("L/R %.3f (L %.2f pour R 9,92 ; %.2f pour R 10,05) cout %.2f  rms haut %.2f bas %.2f vis %.2f bord %.2f px  f %.0f"%(LR,LR*9.92,LR*10.05,c,*[np.sqrt((x**2).mean()) for x in (h,b,v,e)],np.exp(p[0])))
