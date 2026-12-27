# -*- coding: utf-8 -*-
"""Pas des vis de latte : projection a une dimension calee sur les vis des lames de charniere (cotes K), photos z1ljcq, kg2lec (porte droite d'un TBM 900) et kf8zad (porte gauche)."""
import numpy as np
from scipy.optimize import least_squares
f=lambda z,s: z[0]+z[1]/(z[2]-s)
inv=lambda z,x: z[2]-z[1]/(np.asarray(x)-z[0])
def cale(S,X,z0): r=least_squares(lambda z:f(z,np.array(S))-np.array(X),z0,x_scale=np.abs(z0),max_nfev=4000); return r.x,r.fun
# z1ljcq
S=[84.77,83.29,81.81,66.18,64.70]; X=[1048.3,1000,955.8,658.5,650.5]; z,r=cale(S,X,[500.,9000.,101.]); print("z1ljcq calage",np.round(z,2),"residus",np.round(r,2))
AR=[919.7,872.8,833.5,799.5,771,746.5]; MI=[736,718,702.5,688.5,676,664.5]; AV=[637.5,629,621.5,614.5,608.5,603,597]
for n,q in (("arriere",AR),("milieu",MI),("avant",AV)): s=inv(z,q); print("   %-8s"%n,np.round(-s,2),"pas",np.round(-np.diff(s),2),"moyen %.3f"%(-np.diff(s).mean()))
print("   bouts : arriere",np.round(-inv(z,[930,741]),2),"milieu",np.round(-inv(z,[742.5]),2))
# meme chose en imposant un pas constant dans chaque troncon, et les vis des lames comme seules cotes
def libre(x):
    z=x[:3]; r=list(f(z,np.array(S))-X); 
    for (s0,p),q in zip((x[3:5],x[5:7],x[7:9]),(AR,MI,AV)): r+=list(f(z,s0-p*np.arange(len(q)))-q)
    return np.array(r)
R=least_squares(libre,[*z,80.,1.2,73,1.1,62,1.05],max_nfev=8000,x_scale=[500,9000,100,1,.1,1,.1,1,.1]); x=R.x; print("   pas constants : arriere debut %.2f pas %.3f | milieu %.2f pas %.3f | avant %.2f pas %.3f ; residus max %.2f px"%(-x[3],x[4],-x[5],x[6],-x[7],x[8],np.abs(R.fun).max()),np.round(R.fun[:5],1))
# kg2lec : seules les vis de la lame du milieu sont connues, plus le pas constant
MI2=[1089,1034,989,946,909,874.5]; AR2=[1193,1120]; LA=[857,833]; AV2=[791,767.5,746]
def lib2(y):
    z=y[:3]; r=list(f(z,np.array([66.18,64.70]))-LA)
    for (s0,p),q in zip((y[3:5],y[5:7]),(MI2,AV2)): r+=list(f(z,s0-p*np.arange(len(q)))-q)
    r+=[f(z,y[7])-1120,f(z,y[7]+y[8])-1193,(y[4]-x[6])*30,(y[6]-x[8])*30]; return np.array(r)
R2=least_squares(lib2,[400.,9000.,86.,73,1.1,62,1.05,74.3,1.2],max_nfev=9000,x_scale=[500,9000,100,1,.1,1,.1,1,.1]); y=R2.x; print("kg2lec : milieu debut %.2f pas %.3f | avant debut %.2f pas %.3f | arriere premiere vis %.2f pas %.3f ; res"%(-y[3],y[4],-y[5],y[6],-y[7],y[8]),np.round(R2.fun,1))
# kf8zad : lame avant connue
SF=[45.05+q for q in (0,.50,1.38,2.25)]; XF=[762,710,625,548]; AF=[489.5,407,335,267,207,152,101,52.5]
def lib3(w): z=w[:3]; return np.r_[f(z,np.array(SF))-XF,f(z,w[3]+w[4]*np.arange(len(AF)))-AF]
R3=least_squares(lib3,[-1200.,36000.,65.,48,1.05],max_nfev=9000,x_scale=[500,9000,100,1,.1]); w=R3.x; print("kf8zad : premiere vis b %.2f (a %.2f) pas %.3f ; res"%(w[3]-45.05,-w[3],w[4]),np.round(R3.fun,1))
