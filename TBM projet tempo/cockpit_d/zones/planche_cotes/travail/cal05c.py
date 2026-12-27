# cal05c.py : cale la photo 05c sur les vis des platines ; axe de la tirette de prise statique (flasque et bouton vus de cote)
import sys, json; sys.path.insert(0,".")
import ortho as O, numpy as np
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Ro
c1=lambda X,Y:(X/4.6,220+Y/4.6); c2=lambda X,Y:(440+X/5.2,190+Y/5.2)
P=[(-103.0,49.2,.0,*c1(106,325)),(68.7,49.0,.0,*c1(1908,153)),(-105.4,-49.7,.0,*c1(222,1388)),(66.3,-49.9,.0,*c1(2072,913)),(89.0,49.2,.0,*c2(37,315)),(260.7,49.0,.0,*c2(1137,208)),(86.6,-49.7,.0,*c2(228,1145)),(258.3,-49.9,.0,*c2(1325,852)),(279.4,-57.2,.6,*c2(1435,873)),(375.8,-57.2,.6,*c2(1840,757)),(279.4,51.6,.6,*c2(1222,183)),(376.2,51.6,.6,*c2(1638,147)),(396.8,51.6,1.4,*c2(1720,143)),(396.6,-56.6,1.4,*c2(1915,740))]
P=np.array(P); X=O.H_de("bas",P[:,0],P[:,1],0.0)+np.outer(P[:,2],O.repere("bas")[3])/25.4; Q=P[:,3:]
def proj(p,X):
    c=p[:3]; M=Ro.from_rotvec(p[3:6]).as_matrix(); q=(X-c)@M.T; f=p[6]*1000; x=q[:,0]/q[:,2]; y=q[:,1]/q[:,2]; r2=x*x+y*y; k=1+p[7]*r2; return np.c_[575.5+p[8]*100+f*x*k,323.5+p[9]*100+f*y*k]
def res(p,w=.3): return np.r_[(proj(p,X)-Q).ravel(),p[7]*20,p[8]*w,p[9]*w]
S=[]
for w in (.3,6):
    m=None
    for cx in (12,8,3):
        for cy in (18,24):
            for ca in (-135,-142):
                c=np.array([cx,cy,ca],float); z=np.array([-6,6.5,-114.7])-c; z/=np.linalg.norm(z); x=np.cross(z,[0,1,0]); x/=np.linalg.norm(x); y=np.cross(z,x); y=-y if y[1]>0 else y; x=np.cross(y,z); M=np.stack([x,y,z]); s=least_squares(res,np.r_[c,Ro.from_matrix(M).as_rotvec(),.9,0,0,0],args=(w,),loss="soft_l1",x_scale=[1,1,1,.1,.1,.1,.1,.1,1,1],max_nfev=800)
                if m is None or s.cost<m.cost: m=s
    p=m.x; e=np.sqrt(((proj(p,X)-Q)**2).sum(1)); print("camera",p[:3].round(2),"focale %.0f k %.3f centre"%(p[6]*1000,p[7]),(p[8:]*100).round(0),"ecart moyen %.2f max %.2f px"%(e.mean(),e.max())); S.append(p)
    P0=O.H_de("bas",np.array([316.0]),np.array([-48.5]),0.0)[0]; near=np.array([8,9,13,7]); d=(Q-proj(p,X))[near].mean(0)
    px=lambda a: proj(p,P0+np.c_[-np.atleast_2d(np.array(a,float))[:,0],np.atleast_2d(np.array(a,float))[:,1],-np.atleast_2d(np.array(a,float))[:,2]]/25.4)+d
    J=px([(0,0,0),(1,0,0),(0,1,0),(0,0,1)]); print("  d/x'",(J[1]-J[0]).round(2),"d/y'",(J[2]-J[0]).round(2),"d/z'",(J[3]-J[0]).round(2),"decalage local",d.round(2))
    t=np.linspace(0,2*np.pi,181)
    for nom,(g,dr,ht,bs) in {"bouton":(1688,1783,678,842),"flasque":(1548,None,628,840)}.items():
        # disque de rayon r centre (0, y', z') dans un plan incline de l'angle a autour de x' : on essaie axe horizontal (a=0) et axe perpendiculaire a la tole (24,4)
        for a in (0.0,24.4):
            n=np.array([0,np.sin(np.radians(a)),np.cos(np.radians(a))]); v=np.array([0,np.cos(np.radians(a)),-np.sin(np.radians(a))])
            def f(w):
                C=px(np.array([[r_*0 for r_ in range(3)]])) if 0 else px(np.c_[w[2]*np.cos(t),w[0]+w[2]*np.sin(t)*v[1],w[1]+w[2]*np.sin(t)*v[2]]); L=[C[:,0].min()-c2(g,0)[0],C[:,1].min()-c2(0,ht)[1],C[:,1].max()-c2(0,bs)[1]]
                if dr: L.append(C[:,0].max()-c2(dr,0)[0])
                return L
            s=least_squares(f,[0,15,11]); print("  %-8s plan incline de %4.1f : y' %.1f z' %.1f r %.1f ecarts"%(nom,a,*s.x),s.fun.round(1))
json.dump([q.tolist() for q in S],open("cal05c.json","w"))
