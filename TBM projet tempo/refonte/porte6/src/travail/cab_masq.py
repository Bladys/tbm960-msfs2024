import os,sys,json; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import cab_faux; from cab_faux import T
import numpy as np, peau as K, pieces6_cabine as C
from PIL import Image,ImageDraw
Z=np.load(T+"refonte/porte6/essai_montage/avant.npz"); P=Z["P"]/.0254; meta=json.loads(str(Z["meta"]))
im=Image.new("RGB",(1500,1500),"white"); d=ImageDraw.Draw(im); X0,A0,E=17.0,-146.0,88.0   # carte s 17..34, a -146..-163
f=lambda q:[tuple(p) for p in np.stack([(q[:,0]-X0)*E,(A0-q[:,1])*E],1)]
for n,col in (("SIE_023_02","#6699ff"),("SIE_023_02_MASQUE","#ff8866")):
    X=np.concatenate([P[p["deb"]:p["deb"]+p["n"]] for p in meta if p["noeud"]==n]); q,e=K.vers_carte(X.reshape(-1,3)); q=q.reshape(-1,3,2); e=e.reshape(-1,3); print(n,len(X),"s %.1f..%.1f a %.1f..%.1f e %.0f..%.0f"%(q[...,0].min(),q[...,0].max(),q[...,1].min(),q[...,1].max(),e.min(),e.max()))
    for t,h in zip(q,e):
        if n=="SIE_023_02" and h.min()>-12 : d.polygon(f(t),outline="#0033aa",fill="#cfe0ff" )
    # trace a e=0 , -3 , -7
    for lv,cc in ((0,"red" if "MASQ" in n else "blue"),(-3,"orange" if "MASQ" in n else "cyan"),(-7,"#aa7700" if "MASQ" in n else "#008888")):
        for t,h in zip(q,e):
            s=[]
            for i in range(3):
                a,b=h[i]-lv,h[(i+1)%3]-lv
                if a*b<0: s.append(t[i]+(t[(i+1)%3]-t[i])*a/(a-b))
            if len(s)==2: d.line(f(np.array(s)),fill=cc,width=3)
    m=(e.min(1)<0)&(e.max(1)>0); 
    if m.any(): print("   coupe e=0 : s %.2f..%.2f a %.2f..%.2f"%(q[m][...,0].min(),q[m][...,0].max(),q[m][...,1].min(),q[m][...,1].max()))
for n,cc in (("masque_g","black"),("boite_masque_g","black"),("montant_arriere_g","grey")): q=K.C(n).q; d.line(f(np.r_[q,q[:1]] if K.C(n).ferme else q),fill=cc,width=2); print(n,q.min(0).round(2),q.max(0).round(2))
ext,tr=C.haut(1); d.line(f(np.r_[ext.q,ext.q[:1]]),fill="#00aa00",width=3)
for t in tr: d.line(f(np.r_[t.q,t.q[:1]]),fill="#00aa00",width=3)
im.save(T+"refonte/porte6/img/cabine/masque_carte.png")
