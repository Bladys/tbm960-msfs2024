# -*- coding: utf-8 -*-
"""Rapports de longueurs le long de la charniere sur z1ljcq (TBM 900) : le birapport ne depend d'aucune camera."""
import numpy as np
from scipy.optimize import least_squares
RA=np.array([(919.7,282),(872.8,311),(833.5,335.5),(799.5,355.5),(771,374),(746.7,389)]); MI=np.array([(736.3,401.3),(718,411.7),(703,420.7),(688.7,429.3),(676.3,437.3),(664.8,443.7)]); AV=np.array([(637,459.7),(629.2,464.3),(622,468.7),(613.7,472.7),(607.3,476),(601.7,479.3),(596,482.7),(590.7,485.7)])
BR=np.array([(1049,224),(1000,252),(955,276.5)]); BM=np.array([(659,450.3),(651,455)])
al=np.vstack([RA,MI,AV]); c=al.mean(0); d=np.linalg.svd(al-c)[2][0]; d*=np.sign(-d[0]); s=lambda P:(np.asarray(P,float)-c)@d
print("ecart a la droite :",np.round(((al-c)@np.array([-d[1],d[0]])),1)); print("boulons de charniere, ecart a la droite :",np.round(((BR-c)@np.array([-d[1],d[0]])),1),np.round(((BM-c)@np.array([-d[1],d[0]])),1))
def f(h,x): return (h[0]*x+h[1])/(h[2]*x+1)
def cale(gr,pas_libre=True):
    """h : abscisse (pas de la bande arriere = 1) ; chaque bande a son origine et son pas"""
    n=len(gr); z0=np.r_[.02,0,0]; 
    def r(z):
        h=z[:3]; e=[]; k=3
        for i,P in enumerate(gr):
            if i==0: o,p=0.,1.
            else: o,p=z[k],z[k+1]; k+=2
            t=o+p*np.arange(len(P)); x=(t-h[1])/(h[0]-h[2]*t); e.append(x-s(P))
        return np.concatenate(e)
    z=np.r_[z0]; 
    for i in range(1,n): z=np.r_[z,6*i,1.]
    b=None
    for c0 in (-.004,-.003,-.002,-.001,.001,.002,.003):
        zz=z.copy(); x=s(gr[0]); zz[2]=c0; A=np.c_[x,np.ones(len(x))]; t=np.arange(len(x)); zz[:2]=np.linalg.lstsq(A,t*(c0*x+1),rcond=None)[0]
        try: q=least_squares(r,zz,x_scale=np.maximum(np.abs(zz),1e-3))
        except Exception: continue
        if b is None or q.cost<b.cost: b=q
    return b
b=cale([RA]); print("bande arriere seule : residus px",np.round(b.fun,2)," boulons charniere arriere",np.round(f(b.x[:3],s(BR)),2)," milieu",np.round(f(b.x[:3],s(BM)),2)," MI",np.round(f(b.x[:3],s(MI)),2)," AV",np.round(f(b.x[:3],s(AV)),2))
b=cale([RA,MI,AV]); print("trois bandes a pas libres : residus",np.round(b.fun,1)); print("  origines et pas :",np.round(b.x[3:],2)," boulons charniere arriere",np.round(f(b.x[:3],s(BR)),2)," milieu",np.round(f(b.x[:3],s(BM)),2))
# fin de la lame arriere, bouts des bandes, pli
for nom,P in (("lame arriere : bout avant",(935,281)),("lame arriere : bout arriere",(1074,212)),("bande arriere : bout arriere",(931,275)),("bande arriere : bout avant",(741,396)),("bande milieu : bout arriere",(741,398)),("pli a la latte",(806,372)),("pli, un peu plus loin",(800,366))): print("  %-30s t=%.2f"%(nom,f(b.x[:3],s(P))))
