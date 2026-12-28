import sys, numpy as np; sys.path[:0]=["refonte/porte6/src","refonte/avion/src/fuselage","refonte/retours_copie8/prise"]
from scipy.optimize import least_squares
from scipy.spatial import cKDTree
import peau as K, pieces6_prise as PR, cale02 as A
c=K.C("vitre_porte"); L=c.longueur_mm if not callable(c.longueur_mm) else c.longueur_mm(); s=np.linspace(0,L,1500)[:-1]; VI=K.point(c.a(s)); g=K.C("porte_pilote"); Lg=g.longueur_mm if not callable(g.longueur_mm) else g.longueur_mm(); JO=K.point(g.a(np.linspace(0,Lg,3000)[:-1])); JO=JO[(JO[:,1]>13)&(JO[:,2]>-140)]
print("vitre",VI.min(0).round(1),VI.max(0).round(1),"joint",JO.min(0).round(1),JO.max(0).round(1))
def nr(p,Q,t,n):
    e,i=cKDTree(p).query(Q); v=p[i]-Q; return (v*n).sum(1)
def res(w): return np.r_[(A.pr(w,np.array(A.C))-A.q2).ravel()*1.5,nr(A.pr(w,VI),A.B,A.tB,A.nB)*.7,nr(A.pr(w,JO),A.J,A.tJ,A.nJ)*.6,(w[6]-1100)/400*3,(w[7]-632)/60*2,(w[8]-360)/60*2]
S=[]
for o in ((-8,22,-142),(-2,24,-138),(-10,20,-130),(0,20,-150),(-14,24,-136),(4,22,-136),(-6,26,-150)):
    for f in (900,1400):
        w0=np.r_[A.regarde(o,(21,20,-128)),o,f,632,360]; z=least_squares(res,w0,loss="soft_l1",f_scale=5,x_scale=np.r_[[.02]*3,[1]*3,60,30,30],max_nfev=200); S.append((z.cost,z.x))
S.sort(key=lambda z:z[0])
for k,w in S[:6]: print("cout %.1f"%k,"oeil",w[3:6].round(1),"f %.0f c %.0f %.0f"%tuple(w[6:]))
w=S[0][1]; r=res(w); n=len(A.B); print("temoins",(r[:4]/1.5).round(1),"\nvitre",(r[4:4+n]/.7).round(1),"\njoint",(r[4+n:4+n+len(A.J)]/.6).round(1)); np.save(A.D+"prise/cale02_b.npy",w)
