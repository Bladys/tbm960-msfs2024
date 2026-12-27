from faisceau_v import *
import numpy as np
v=np.load("faisceau_v.npy"); P,i=unpack(v); CM={}
for n in NOMS: CM[n]=cam(v[i:i+7],PH[n]["c"]); i+=9
def flc(cm,m,c):                       # rayon image -> flanc c
    o,d=cm.ray(m); T=(c*np.linspace(30,10,400)-o[0])/d[0]; Q=o+T[:,None]*d; g=np.abs(Q[:,0])-xflanc(Q[:,2],np.clip(Q[:,1],-23.4,8.9)); k=np.where(g[:-1]*g[1:]<=0)[0]
    if not len(k): return None
    k=k[0]; t=T[k]+(T[k+1]-T[k])*g[k]/(g[k]-g[k+1]); return o+t*d
cm=CM["GU"]
for nom,m in dict(naca_av=(1386.3,2308.6),naca_ar_h=(1486.4,2286.4),naca_ar_b=(1474.3,2313),cadre_av=(1367.8,2307.9),cadre_ar_h=(1502.6,2280.1),cadre_ar_b=(1502.6,2316.7),gpu_av_h=(1700.1,2288.2),gpu_haut=(1725,2284.7),gpu_ar_h=(1754.5,2290.5),gpu_av_b=(1682.8,2338),gpu_ar_b=(1745.3,2321.8),verrou=(1722.6,2304),joint_h=(1776.5,2282.4),joint_b=(1766,2320.6),plac_hg=(1700,2264.4),plac_bd=(1758,2282.4),naca_joint=(1256.1,2346.7)).items():
    q=flc(cm,m,1); print("%-11s"%nom, None if q is None else np.round(q,2), "" if q is None else "s %.2f"%(-3.85-q[2]))
