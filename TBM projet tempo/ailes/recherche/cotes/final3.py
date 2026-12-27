import sys; sys.path.insert(0,"H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/cotes")
import numpy as np, csv, io, contextlib
from naca5 import naca430
from winglet3 import ymoy, ext, inn, res_
O="H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/cotes/"
aH=lambda b:43.25-b/.0254
eo,io_=res_(ext,300),res_(inn,300)
ye=lambda h:float(np.interp(h,eo[::-1,1],eo[::-1,0])); yi=lambda h:float(np.interp(h,io_[::-1,1],io_[::-1,0]))
T=[(0,5.550,5.793),(-.05,5.499,5.783),(-.10,5.449,5.765),(-.15,5.397,5.747),(-.20,5.350,5.728),(-.25,5.299,5.709),(-.30,5.250,5.690),(-.35,5.190,5.672),(-.40,5.133,5.652),(-.434,5.045,5.638),(-.45,4.985,5.630),(-.47,4.890,5.622),(-.49,4.755,5.614),(-.50,4.611,5.612)]
f=open(O+'table_winglet_960.csv','w',newline=''); w=csv.writer(f); w.writerow(['h_sous_sommet_m','y_surface_moyenne_m','y_ext_m','y_int_m','bras_BA_m','bras_BF_m','corde_m','epaisseur_max_normale_mm','H_x','H_y','H_a_BA','H_a_BF'])
for h,b,k in T:
    m=6.106 if h==-.50 else float(ymoy(h)); e=ye(h) if h>=-.40 else None; i=yi(min(h,-.011)) if h>=-.40 else None; ep=None if e is None else round(1000*(e-i)*np.cos(np.radians(13.9)))
    r=[h,round(m,3),e and round(e,3),i and round(i,3),b,k,round(k-b,3),ep,round(m/.0254,1),round(23.5+h/.0254,1),round(aH(b),1),round(aH(k),1)]; w.writerow(r); print(r)
f.close()
X=np.array([0,.0125,.025,.05,.075,.10,.15,.20,.25,.30,.40,.50,.60,.70,.80,.90,.95,1.])
f=open(O+'profils_naca430xx_equivalents.csv','w',newline=''); w=csv.writer(f); w.writerow(['x_nominal','43016_xu','43016_zu','43016_xl','43016_zl','43013.3_xu','43013.3_zu','43013.3_xl','43013.3_zl'])
A=naca430(.16,X); B=naca430(.133,X)
for j,x in enumerate(X): w.writerow([x]+[round(100*float(q[j]),3) for q in A[:4]]+[round(100*float(q[j]),3) for q in B[:4]])
f.close(); print('43016 (%c) xu,zu,xl,zl'); print('; '.join('%.2f,%.2f,%.2f,%.2f'%tuple(100*float(q[j]) for q in A[:4]) for j in range(len(X)))); print('43013.3'); print('; '.join('%.2f,%.2f,%.2f,%.2f'%tuple(100*float(q[j]) for q in B[:4]) for j in range(len(X))))
