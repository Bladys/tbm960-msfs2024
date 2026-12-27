import sys; sys.path.insert(0,".")
import numpy as np, rampe8 as R
for nom,kw in (("dI .95 dK 1.04",dict(mk=1.04)),("dI .98 dK 1.04",dict(marge=.98,mk=1.04)),("id. porte 23.98",dict(marge=.98,mk=1.04,xl=(23.98,23.98,23.95,23.60),arcmax=23.95)),("id. sk .4",dict(marge=.98,mk=1.04,sk=.4)),("id. P libre",dict(marge=.98,mk=1.04,sp=(.2,.12)))):
    r=R.resout(**kw); e,m=R.res(r.x,det=True,**kw); print("%-16s cout %.2f"%(nom,r.cost)," ".join("%s=%s"%(k,np.round(v,2).tolist()) for k,v in m.items()))
    print("     "," ".join("%s %s"%(n,np.round(np.atleast_1d(np.asarray(v,float)),1).tolist()) for n,v in e.items() if np.abs(np.asarray(v,float)).max()>.6)); np.save("rampe9_%s.npy"%nom.replace(" ","_"),r.x)
