from noyau import *
import time; t=time.time(); peau(0,-120,0); print("table",time.time()-t); t=time.time(); P=peau(np.linspace(-30,30,200)[:,None],np.linspace(-150,-100,200)[None],-2.3); print(P.shape,time.time()-t)
rng=np.random.default_rng(1); s=rng.uniform(-55,55,3000); a=rng.uniform(-170,-95,3000); e=np.linalg.norm(peau(s,a,-2.3)-peau_exacte(s,a,-2.3),axis=1); print("ecart table max %.4f moyen %.5f po"%(e.max(),e.mean())); i=e.argsort()[-6:]; print(np.c_[s[i],a[i],e[i]].round(3))
