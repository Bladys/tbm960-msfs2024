# -*- coding: utf-8 -*-
"""Comme m_global, avec les coins (crete, arete basse) et l'onglet du nez lus sur les photos, arete basse et pied en lignes brisees."""
from m_global import *
CO={1:g([(467,506)])[0],-1:bd([(410,150)])[0]}; ONG={1:g([(480,512.5),(495,522),(505,529)]),-1:np.array([(181,608),(172,619),(165,628)])}          # coin du plateau ; ligne entre nid d'abeilles et rampe basse
BN=np.array([1.6,6,12,18,26.]); BF=np.array([1.0,8,18.])
NM=["vp","bc","vf","bf","uh"]+["xe%g"%b for b in BN]+["xf%g"%b for b in BF]+["dthL","dthR","dxL","dyL","dxR","dyR"]; Z0=np.array([.72,1.62,.14,1.03,1.72]+[1.4,1.4,1.6,1.7,1.72]+[.95,.9,.75]+[0,.9,0,0,0,0])
def res4(z,fixe,detail=False):
    z=z.copy()
    for k,v in fixe.items(): z[NM.index(k)]=v
    y=dict(zip(NM,z)); p=dict(th={1:DEG[1]+y["dthL"],-1:DEG[-1]+y["dthR"]},d={1:np.array([y["dxL"],y["dyL"]]),-1:np.array([y["dxR"],y["dyR"]])}); xc=lambda b:K.x_charniere(-45.05-np.asarray(b)); r={}
    xe=lambda b:np.interp(b,BN,[y["xe%g"%t] for t in BN]); xf=lambda b:np.interp(b,BF,[y["xf%g"%t] for t in BF]); U=np.linspace(1.7,4.4,5); B=np.array([1.7,3,4.5,6,8,10,12,14,16,18,21,24,27])
    for c,D_ in ((1,L),(-1,R_)):
        n="G " if c>0 else "D "; o=dict(avant=Q(c,U,.085,0*U,p),libre=Q(c,xc(B-1.7)-.03,.085,B-1.7,p),crete=Q(c,U,y["vp"],0*U+y["bc"],p),arete=Q(c,xc(B)-xe(B),y["vp"],B,p),pied=Q(c,xc(B-.7)-xf(B-.7),y["vf"],B-.7,p),pieda=Q(c,U,y["vf"],0*U+y["bf"],p))
        if c<0: o["haut"]=Q(c,0*B+y["uh"],y["vp"],B,p)
        for k,P in D_.items(): r[n+k]=dist(P,o[k])/np.sqrt(len(P))
        coin=Q(c,xc(y["bc"])-xe(1.6),y["vp"],y["bc"],p)[0]; pied=Q(c,xc(y["bf"])-xf(1.0),y["vf"],y["bf"],p)[0]; r[n+"coin"]=(coin-CO[c])*.7; r[n+"onglet"]=dist(ONG[c],np.array([coin,pied]))/np.sqrt(3)*1.0
    r["reg"]=np.array([y["dthL"]/1.5,y["dthR"]/1.5,*(z[-4:]/2.0),*(np.diff([y["xe%g"%t] for t in BN],2)/.35)]); return r if detail else np.concatenate(list(r.values()))
def cale4(fixe):
    s=least_squares(lambda z:res4(z,fixe),Z0,x_scale=np.r_[.1,.4,.05,.3,.3,.2*np.ones(8),1,1,2,2,2,2],diff_step=1e-3,loss="soft_l1",max_nfev=50); z=s.x.copy()
    for k,v in fixe.items(): z[NM.index(k)]=v
    return s.cost,z,res4(z,fixe,True)
if __name__=="__main__":
    for nom,fx in (("libre",{}),("vp .66",dict(vp=.66)),("vp .72",dict(vp=.72)),("vp .78",dict(vp=.78)),("vp .72 bc 1.9",dict(vp=.72,bc=1.9)),("vp .70 bc 2.1",dict(vp=.70,bc=2.1))):
        c,z,r=cale4(fx); print("%-14s cout %.1f | "%(nom,c)+" ".join("%s=%.2f"%t for t in zip(NM,z)),flush=True); print("      "+" ; ".join("%s %.1f"%(k,np.sqrt(np.sum(v**2))) for k,v in r.items()))
