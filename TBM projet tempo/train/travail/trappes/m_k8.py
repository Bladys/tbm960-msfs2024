# -*- coding: utf-8 -*-
"""kf8zad : pas des vis de latte compares au pas des boulons de la lame avant, par birapport sur la droite de charniere."""
import numpy as np
from scipy.optimize import least_squares
L=np.array([(488,211),(406,268),(334,315),(267,358),(206,398),(150,436),(100,467),(53,499)],float); B=np.array([(547,190),(625,138),(710,80)],float)
c=L.mean(0); d=np.linalg.svd(L-c)[2][0]; d*=np.sign(-d[0]); s=lambda P:(np.asarray(P,float)-c)@d; n=np.array([-d[1],d[0]])
print("ecart a la droite latte",np.round((L-c)@n,1)," boulons",np.round((B-c)@n,1))
f=lambda h,x:(h[0]*x+h[1])/(h[2]*x+1)
b=None
for h2 in (-.003,-.002,-.001,-.0005,.0005,.001,.002,.003):
    x=s(L); t=np.arange(len(x)); A=np.c_[x,np.ones(len(x))]; z=np.r_[np.linalg.lstsq(A,t*(h2*x+1),rcond=None)[0],h2]
    q=least_squares(lambda h:((t-h[1])/(h[0]-h[2]*t))-x,z,x_scale=np.maximum(np.abs(z),1e-3))
    if b is None or q.cost<b.cost: b=q
h=b.x; print("residus px",np.round(b.fun,2)); t=f(h,s(B)); print("boulons de la lame avant, en pas de latte :",np.round(t,2)," pas",np.round(-np.diff(t),2))
for nom,P in (("fin de la latte",(516,200)),("debut de la lame",(528,195)),("bord avant de la lame",(745,60)),("bord avant de la porte",(752,66)),("noeuds 1",(541,125)),("noeud 2",(610,85)),("noeud 3",(682,40))): print("  %-26s t=%.2f"%(nom,f(h,s(P))))
