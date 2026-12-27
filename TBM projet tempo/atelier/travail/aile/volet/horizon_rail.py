# -*- coding: utf-8 -*-
"""horizon du nez du volet sorti, tout pres du rail interieur (t = 16 a 260 mm) : photo DGA contre nez commun ; moyenne sur +-w px le long du nez"""
import sys; sys.dont_write_bytecode=True
sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/volet")
from pose_dga import *
from scipy.ndimage import map_coordinates
im=np.asarray(Image.open(SRC).convert("RGB"),float); R=G.RAIL_I
def nez(t): P,q=section_plan(R,t); m=int(q[:,0].argmin()); return P[24:m+1],q[24:m+1]
for t in (16,24,32,40,50,60,75,90,110,130,160,200,260,340,440):
    P,q=nez(float(t)); p=px(P); a,b=px(nez(t-15.)[0]),px(nez(t+15.)[0]); m=min(len(a),len(b),len(p)); u=np.array([b[:,0].mean()-a[:,0].mean(),b[:,1].min()-a[:,1].min()]); u/=np.linalg.norm(u); n=np.array([-u[1],u[0]]); n=n if n[1]<0 else -n      # n : vers le haut de l'image (vers la levre)
    k=int((p@n).argmax()); h=p[k]; d=np.linspace(-8,10,145); w=np.linspace(-2.5,2.5,11) if t<100 else np.linspace(-5,5,21); w=w[(w*4.0*1.0>-(t-14))] if u[0]<0 else w[(-w*4.0>-(t-14))]
    C=np.zeros((len(d),3))
    for i,v in enumerate(d): z=h+v*n+w[:,None]*u; C[i]=[map_coordinates(im[:,:,j],[z[:,1],z[:,0]],order=1).mean() for j in range(3)]
    L=C.mean(1); bl=C[:,2]-C[:,0]; hi=np.median(L[d<-3]); lo=L[(d>0)].min(); s=(hi+lo)/2; i=np.nonzero((L[:-1]>s)&(L[1:]<=s)&(d[:-1]>-6))[0]; e=d[i[0]] if len(i) else np.nan
    hb=np.median(bl[d<-3]); lb=bl[d>0].min(); sb=(hb+lb)/2; ib=np.nonzero((bl[:-1]>sb)&(bl[1:]<=sb)&(d[:-1]>-6))[0]; eb=d[ib[0]] if len(ib) else np.nan
    print("t %4d  horizon s %5.0f : lumiere %5.1f px  bleu %5.1f px (%.1f mm)   L %.0f->%.0f"%(t,q[k,0],e,eb,eb*4.0,hi,lo),"profil L", np.round(L[::12]).astype(int).tolist())
