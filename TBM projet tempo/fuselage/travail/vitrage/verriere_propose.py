"""Proposition de remplacement de src/verriere.npz (fichier commun, laisse intact) : ecrit travail/vitrage/verriere_propose.npz.
1. creux de la verriere a x = 0 comble (pied et tete du montant droits, comme sur les vues de face du 960 et du 980) ;
2. couture basse du cadre lissee : dans ajuster_verriere.py elle est plafonnee a a = -94,8, d'ou un palier de x = 11 a 18,6 puis un coude, absents des photos ; points mesures sur les deux vues de face et sur N330KT ;
3. ecart a la surface du nez resorbe derriere la couture (exponentielle), comme dans l'ajustement d'origine."""
import sys, os, numpy as np
W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/"; sys.path[:0]=[W+"src"]
import surface_fuselage as S
ICI=os.path.dirname(os.path.abspath(__file__)); LONG=4.0
COUTURE=[(0,-94.3),(2,-94.28),(4,-94.18),(6,-94.02),(8,-93.87),(10,-93.77),(12,-93.77),(13.6,-93.87),(15,-94.07),(16.4,-94.4),(17.6,-94.83),(18.9,-95.42),(20.2,-96.2),(21.6,-97.28),(22.8,-98.65)]      # (|x|, a) : moyenne des deux vues de face, crete du filet de mastic suivie colonne par colonne ; au-dela : couture commune
th,aa,R0,sth,sa=S._verriere(); R0=R0.copy(); sa0=sa.copy()
# couture : |x| sur la surface du nez -> a
x_=lambda t,a:S.pont(t,a)*np.sin(t); X0=x_(sth,sa0); m=X0>23.4; Q=np.array(COUTURE,float); f=S.pchip(np.r_[Q[:,0],X0[m]],np.r_[Q[:,1],sa0[m]]); sn=sa0.copy()
for _ in range(30): sn=f(x_(sth,sn))
k=np.exp(-.5*(np.arange(-12,13)/4.0)**2); k/=k.sum(); v=np.r_[sn[12:0:-1],sn,2*sn[-1]-sn[-2:-14:-1]]; sl=np.convolve(v,k,"valid"); g=np.clip((np.degrees(sth)-66)/6,0,1); sn=sl*(1-g)+sn*g      # lissage, sauf au bout
# 1. creux a x = 0
R=R0.copy(); mx=0
for j,b in enumerate(aa):
    if b>-92.0: continue
    yc=float(S.YC(b)); y=yc+R[:,j]*np.cos(th); x=R[:,j]*np.sin(th); i=int(np.where(x<5.0,y,-1e9).argmax()); q=np.clip((-92.0-b)/2.0,0,1)
    if i: d=(y[i]-y[:i])*q; mx=max(mx,float(d.max())); R[:i,j]+=d/np.cos(th[:i])
print("creux comble : %.2f in au plus"%mx)
# 3. raccord exact sur la nouvelle couture
S._V=(th,aa,R,sth,sn); e=S.pont(sth,sn)-S.verriere(sth,sn); print("ecart nez - verriere sur la nouvelle couture : min %.3f max %.3f"%(e.min(),e.max()))
E=np.interp(th,sth,e); E=np.where(th<=sth[-1],E,e[-1]*np.clip(1-(th-sth[-1])/np.radians(6),0,1)); d=np.interp(th,sth,sn)[:,None]-aa[None]; R=R+E[:,None]*np.exp(-np.clip(d,0,None)/LONG); S._V=(th,aa,R,sth,sn); e=S.pont(sth,sn)-S.verriere(sth,sn); print("reste %.4f"%np.abs(e).max())
np.savez(os.path.join(ICI,"verriere_propose.npz"),th=th,a=aa,R=R,sth=sth,sa=sn)
for i in range(0,160,8): print("th %5.1f x %6.2f  a commune %8.2f  proposee %8.2f"%(np.degrees(sth[i]),x_(sth[i],sn[i]),sa0[i],sn[i]))
D=R-R0; vis=d>0; print("deplacement radial derriere la couture : min %.2f max %.2f"%(D[vis].min(),D[vis].max()))
for b in (-96,-98,-100,-104,-110,-122): j=int(np.abs(aa-b).argmin()); print("a",aa[j]," ".join("%.0f:%.2f"%(np.degrees(th[i]),D[i,j]) for i in range(0,80,6)))
