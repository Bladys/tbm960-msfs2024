import sys, os, numpy as np
W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/"
sys.path[:0]=[W+"fus3/coffre", W+"fus3/coffre/src"]
from lvyd import Cam
import cotes_fuselage as F, tolerie as T, mouv_fus_coffre as K
from scipy.optimize import least_squares
c=Cam("LVYd_j"); k,C=F.contour("soute"); C=T.serre(C,.3,.3); P=k.point(C); s=lambda x,y: np.array([823+x/3.957,y/3.957])
G=[s(78,660),s(82,560),s(88,400),s(96,200),s(104,20)]; D=[s(797,630),s(812,540),s(833,400),s(866,200),s(897,20)]; B=[s(200,744),s(400,738),s(600,732)]
def rot(A,B_,deg,Q):
    u=(B_-A)/np.linalg.norm(B_-A); t=np.radians(deg); r=Q-A; return A+r*np.cos(t)+np.cross(u,r)*np.sin(t)+np.outer(r@u,u)*(1-np.cos(t))
def ecart(q, A, B_, detail=False):
    X=c.proj(rot(A,B_,q,P)); E=[]
    seg=lambda p,axe: None
    n=len(X); Xj=np.roll(X,-1,0)
    def coupe(v,axe):      # intersections du contour projete avec x=v (axe 0) ou y=v (axe 1)
        o=[]; 
        for a,b in zip(X,Xj):
            if (a[axe]-v)*(b[axe]-v)<=0 and a[axe]!=b[axe]: w=(v-a[axe])/(b[axe]-a[axe]); o.append(a[1-axe]+w*(b[1-axe]-a[1-axe]))
        return o
    for p in G: E.append(min(coupe(p[1],1),default=np.nan)-p[0])
    for p in D: E.append(max(coupe(p[1],1),default=np.nan)-p[0])
    for p in B: E.append(max(coupe(p[0],0),default=np.nan)-p[1])
    return np.array(E)
Ab,Bb=(np.array(v) for v in ((24.763,8.283,-79.0),(25.326,7.805,-90.6))); An,Bn=(np.array(v) for v in F.AXES["PORTE_SOUTE"][:2])
for nom,A,B_ in (("base",Ab,Bb),("neuf",An,Bn)):
    for q in (-100,-104,-108,-112,-116,-120): e=ecart(q,A,B_); print(nom,q,"rms %.2f px"%np.sqrt(np.nanmean(e**2)), e.round(1).tolist())
print("1 pouce =",np.linalg.norm(np.diff(c.proj([(25,8,-79),(25,8,-89)]),axis=0))/10,"px")
