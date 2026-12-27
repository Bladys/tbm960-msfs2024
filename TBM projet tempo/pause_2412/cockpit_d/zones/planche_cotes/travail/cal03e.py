# cal03e.py : cale la photo 03e (N960xx 2025, disposition C) sur mes propres reperes de la tole "bas" : 17 points, focale et centre inconnus
import sys, json; sys.path.insert(0,".")
import ortho as O, numpy as np
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Ro
a1=lambda X,Y:(400+(X-147)/4.885,100+(Y-245)/4.885); a2=lambda X,Y:(700+(X-47.5)/4.725,100+(Y-236.5)/4.725)
P=[(-362.1,52.6,.6,*a1(380,204)),(-276.4,52.4,.6,*a1(1254,202)),(-362.9,-56.75,.6,*a1(118,1843)),(-276.1,-56.75,.6,*a1(973,1975)),(-258.3,40.3,1.6,*a1(1412,403)),(-248.6,18.2,.3,*a1(1465,782)),(-382.2,54.1,1.6,*a1(212,191)),(-319.5,-20.7,0,*a1(605,1336)),(-299.9,-41.3,0,*a1(750,1683)),
   (-230.4,18.1,.3,*a2(107,767)),(-199.3,40.0,1.6,*a2(552,411)),(-182.7,52.6,1.6,*a2(801,203)),(-182.9,-57.1,1.6,*a2(508,2090)),(-123.4,-57.1,1.6,*a2(1303,2204)),(-169.7,-51.0,1.4,*a2(683,2001)),(-136.2,-51.1,1.4,*a2(1134,2060)),(-198.9,-39.7,1.6,*a2(337,1747))]
GT=float(__import__("sys").argv[1]) if len(__import__("sys").argv)>1 else -18.0
P+=[(-123.7,52.6,1.6,1030.5,97),(-547,54.1,1.8,154.3,92.3),(GT-85.2,49.2,.0,1095,109.5),(GT-87.6,-49.7,.0,1027.3,493.5)]
PC=[(-548.7,-101.6,1.8,156.5,37),(-329.5,-263.8,-1.5,564.5,524),(-278.1,-263.8,-1.5,671.7,544)]
P=np.array(P); X=O.H_de("bas",P[:,0],P[:,1],0.0)+np.outer(P[:,2],O.repere("bas")[3])/25.4; Q=P[:,3:]
PC=np.array(PC); X=np.r_[X,O.H_de("colonne",PC[:,0],PC[:,1],0.0)+np.outer(PC[:,2],O.repere("colonne")[3])/25.4]; Q=np.r_[Q,PC[:,3:]]
def proj(p,X):
    c=p[:3]; M=Ro.from_rotvec(p[3:6]).as_matrix(); q=(X-c)@M.T; f=p[6]*1000; x=q[:,0]/q[:,2]; y=q[:,1]/q[:,2]; r2=x*x+y*y; k=1+p[7]*r2; return np.c_[575.5+p[8]*100+f*x*k,323.5+p[9]*100+f*y*k]
def res(p): return np.r_[(proj(p,X)-Q).ravel(),p[7]*20,p[8]*6,p[9]*6]
m=None
for cx in (2,6,-3):
    for cy in (18,24):
        for ca in (-130,-138):
            c=np.array([cx,cy,ca],float); z=np.array([8.5,6.5,-114.7])-c; z/=np.linalg.norm(z); x=np.cross(z,[0,1,0]); x/=np.linalg.norm(x); y=np.cross(z,x); y=-y if y[1]>0 else y; x=np.cross(y,z); M=np.stack([x,y,z]); s=least_squares(res,np.r_[c,Ro.from_matrix(M).as_rotvec(),1.2,0,0,0],loss="soft_l1",f_scale=1.0,x_scale=[1,1,1,.1,.1,.1,.1,.1,1,1],max_nfev=600)
            if m is None or s.cost<m.cost: m=s
p=m.x; e=proj(p,X)-Q; print("camera x %.2f y %.2f a %.2f ; focale %.0f px ; k %.3f ; ecart moyen %.2f px, max %.2f"%(*p[:3],p[6]*1000,p[7],np.sqrt((e**2).sum(1)).mean(),np.sqrt((e**2).sum(1)).max())); print('centre',np.round(p[8:]*100,1)); print(np.round(e,1).tolist()); json.dump(p.tolist(),open("cal03e.json","w"))
