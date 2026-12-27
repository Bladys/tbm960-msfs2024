# quelle piece dessine la collerette noire du masque, et avec combien de facettes (vue de la case 6 du controle 2)
import os,sys,json,numpy as np
T="H:/TBM 980/TBM 960/TBM projet tempo/"; sys.path[:0]=[T+"refonte/porte6/src"]; import peau as K
Z=np.load(T+"refonte/porte6/src/travail/cab_montage/avant.npz"); P=Z["P"]/.0254; meta=json.loads(str(Z["meta"]))
c0=K.C("masque_g"); cen=c0.q.mean(0)
for n in sorted({p["noeud"] for p in meta if p["noeud"].startswith("SIE_023")}):
    for mat in sorted({p["mat"] for p in meta if p["noeud"]==n}):
        X=np.concatenate([P[p["deb"]:p["deb"]+p["n"]] for p in meta if p["noeud"]==n and p["mat"]==mat]); V=X.reshape(-1,3); q,e=K.vers_carte(V); l,d=c0.proche(q)
        g=np.abs(d)<25; print(n,mat,len(X),"tri ; e %.1f..%.1f"%(e.min(),e.max()),"pres du bord de coupe:",int(g.sum()), "d %.1f..%.1f"%(d.min(),d.max()))
        if g.any():
            # profil : par anneau de meme d
            u=np.unique(np.round(np.c_[l[g],d[g],e[g]],1),axis=0); h,b=np.histogram(u[:,1],bins=np.arange(-25,26,2)); print("    points par distance",[(round(x),int(k)) for x,k in zip(b,h) if k])
print("coupe",c0.longueur_mm, len(c0.stations(24)))
