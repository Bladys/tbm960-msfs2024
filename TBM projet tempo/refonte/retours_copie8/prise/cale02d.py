import sys, numpy as np; sys.path[:0]=["refonte/porte6/src","refonte/avion/src/fuselage","refonte/retours_copie8/prise"]
from scipy.optimize import least_squares
from scipy.spatial import cKDTree
import peau as K, pieces6_prise as PR, cale02 as A
def pts(c,n): L=c.longueur_mm if not callable(c.longueur_mm) else c.longueur_mm(); return K.point(c.a(np.linspace(0,L,n)[:-1]))
VI=pts(K.C("vitre_porte"),1500); CO=pts(PR.contour(),1500); JO=pts(K.C("porte_pilote"),3000); JO=JO[(JO[:,1]>13)&(JO[:,2]>-140)]
PL=np.array([(420,190),(480,234),(560,292),(600,321),(640,348),(700,391),(760,430),(820,474),(880,515),(940,560),(1000,602)],float); tP,nP=A.nor(PL,1)
J=np.array([(480,107),(520,134),(560,163),(640,217),(720,271),(800,331),(880,389),(960,447),(1040,505)],float); tJ,nJ=A.nor(J,-1)
def nr(p,Q,n): e,i=cKDTree(p).query(Q); return ((p[i]-Q)*n).sum(1)
def res(w): return np.r_[(A.pr(w,np.array(A.C))-A.q2).ravel()*np.array([1,1,.4,.4]),nr(A.pr(w,VI),A.B,A.nB),nr(A.pr(w,CO),PL,nP),nr(A.pr(w,JO),J,nJ)*.7,(w[6]-1250)/400*2,(w[7]-640)/80*2,(w[8]-360)/80*2]
S=[]
for o in ((-8,22,-142),(-2,26,-138),(-10,28,-134),(0,30,-150),(-14,24,-136),(4,26,-136),(-6,30,-146),(-12,32,-140)):
    for f in (1000,1500):
        w0=np.r_[A.regarde(o,(21,20,-128)),o,f,640,360]; z=least_squares(res,w0,loss="soft_l1",f_scale=4,x_scale=np.r_[[.02]*3,[1]*3,60,30,30],max_nfev=250); S.append((z.cost,z.x))
S.sort(key=lambda z:z[0])
for k,w in S[:5]: print("cout %.1f"%k,"oeil",w[3:6].round(1),"f %.0f c %.0f %.0f"%tuple(w[6:]))
w=S[0][1]; r=res(w); a=4+len(A.B); b=a+len(PL); print("temoins",(r[:4]/[1,1,.4,.4]).round(1),"\nvitre",r[4:a].round(1),"\npli",r[a:b].round(1),"\njoint",(r[b:b+len(J)]/.7).round(1)); np.save(A.D+"prise/cale02_0.npy",w)
