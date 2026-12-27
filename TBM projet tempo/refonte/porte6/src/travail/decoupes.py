import sys,time; T="H:/TBM 980/TBM 960/TBM projet tempo/"; sys.path.insert(0,T+"refonte/porte6/src"); import numpy as np, peau as K, pickle
from PIL import Image, ImageDraw
Z=9; im=Image.new("RGB",(1764,1350),(255,255,255)); d=ImageDraw.Draw(im); f=lambda q:[((-88-a)*Z,(75+s)*Z) for s,a in q]; M={}
for i,n in enumerate(K.DECOUPES):
    t=time.time()
    try:
        e,h=K.decoupe(n); c=tuple(int(x) for x in np.random.default_rng(i).integers(120,235,3)); d.polygon(f(e.q),fill=c,outline=(0,0,0))
        for x in h: d.polygon(f(x.q),fill=(255,255,255),outline=(200,0,0))
        d.text(f(e.q.mean(0)[None])[0],n,fill=(0,0,0)); M[n]=K.panneau(e,h,bord_mm=1.2 if "plafond" in n or "haut_" in n else 2,garde_mm=.8,retombee_mm=6); print("%-14s %5.0f mm %2d trous %6d tri %.1f s"%(n,e.longueur_mm,len(h),M[n].nb,time.time()-t))
    except Exception as x: print("ECHEC",n,type(x).__name__,x)
im.save(T+"refonte/porte6/img/peau_plan.png"); pickle.dump({n:(m.V,m.N,m.F,m.UV,m.T.astype(str)) for n,m in M.items()},open(T+"refonte/porte6/src/travail/decoupes.pkl","wb")); print("total",sum(m.nb for m in M.values()))
