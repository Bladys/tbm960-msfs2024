"""positions des vis sans Blender : ecrit vis_h.json et compare aux releves"""
from visr import *
ns2=ns; R=[]
import types
def seme(K,P,d=.31,quoi="peau",n=7): R.append((d,quoi,K.point(np.asarray(P).reshape(-1,2)))); return ns["Piece"]()
class V_: pass
src=open(V+"dev/partie2.py",encoding="utf8").read(); a=src.index("    # vis du cadre :"); b=src.index('    L.append(dict(p=v, nom="VITRE_PB_VIS"'); bloc=src[a:b]; import textwrap
K,C,U,P,Cb,Ch,xm=ns["_pb"](); ab,ah=Cb[2],Ch[2]; bord=lambda a: xm(np.clip(a,ah+.4,ab-.4))-.045; CC,LL=ns["couture"]()
e=dict(ns); e.update(seme=seme,ab=ab,ah=ah,bord=bord,CC=CC,Ch=Ch,Cb=Cb,U=U,P=P,xm=xm); exec(textwrap.dedent(bloc),e)
T_=np.concatenate([r[2] for r in R]); print([len(r[2]) for r in R], len(T_))
old=json.load(open(V+"vis_h.json")); json.dump(T_.round(3).tolist()+old[-78:],open(V+"vis_h.json","w"))
from itertools import combinations
D=np.linalg.norm(T_[:,None]-T_[None],axis=2)+np.eye(len(T_))*9; i,j=np.unravel_index(D.argmin(),D.shape); print("ecart mini entre vis %.2f"%D.min(),T_[i].round(2),T_[j].round(2)); o=np.array(old[-78:-36]); d=np.linalg.norm(T_[:,None]-o[None],axis=2); print("mini avec les vis de la glace droite %.2f"%d.min(),T_[d.min(1).argmin()].round(2))
JO=[T.au_long(c,np.arange(0,T.longueur(c,False)[-1],.05),False) for c,l,_ in ns["joints_cadre"]()]; J_=np.concatenate([K0.point(c) for c in JO]); d=np.linalg.norm(T_[:,None]-J_[None],axis=2).min(1); o=np.argsort(d)[:14]; print("vis les plus proches des joints :",[(round(float(d[k]),2),T_[k].round(2).tolist()) for k in o])
for nom in ("pare_brise_g","pare_brise_d","pilote","vitre_droite"):
    kk,c=F.contour(nom); c=T.serre(T.direct(c),.1,.1); X=kk.point(c); d=np.linalg.norm(T_[:,None]-X[None],axis=2).min(1); k=int(d.argmin()); print(nom,"vis la plus proche %.2f"%d[k],T_[k].round(2))
