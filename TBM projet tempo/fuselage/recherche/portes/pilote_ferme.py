import numpy as np
from interieur import *
from scipy.optimize import brentq
W,H=3840,2560
Y=lambda a,z:Ysec(a,z)*kY
B=lambda X,Yy:(1700+(X-27)/3.27,900+(Yy-184)/3.27)
A=lambda X,Yy:(1400+(X-446)/5.29,900+(Yy-112)/5.29)
CJ=np.array([B(1120,180),B(1135,250),B(1143,450),B(1140,700),B(1137,900)]); PJ=np.array([A(1727,330),A(1724,500),A(1720,700),A(1712,850)])
def res(v,log=None):
    c=np.r_[v[:7],0,0]; r=[]
    P=lambda a,z:proj(c,np.array([[a,Y(a,z),z]]),W,H)[0]
    def add(n,e,s=2.):
        r.append(e/s)
        if log is not None: log.append('%s %.1f'%(n,e))
    for n,a,b,l,rr,t,bb in (('W1',4.842,5.112,45,335,253,593),('W2',5.456,5.725,680,962,287,625),('W3',6.225,6.494,1478,1752,326,662)):
        add(n+'f',P(a,-.355)[0]-B(l,0)[0]); add(n+'a',P(b,-.355)[0]-B(rr,0)[0]); add(n+'t',P((a+b)/2,-.197)[1]-B(0,t)[1]); add(n+'b',P((a+b)/2,-.513)[1]-B(0,bb)[1])
    for z in (-.15,-.25,-.4,-.55,-.7): u=P(5.900,z); add('C%.2f'%-z,u[0]-np.interp(u[1],CJ[:,1],CJ[:,0]))
    for z in (-.3,-.4,-.5): u=P(4.637,z); add('Q%.1f'%-z,u[0]-np.interp(u[1],PJ[:,1],PJ[:,0]))
    add('Qbend',P(4.637,-.575)[1]-A(0,850)[1],3); return np.array(r)
def solve():
    b=None
    for a in (3.0,4.0,5.0):
        for l in (10,16):
            for f in (4500,7000):
                R=look(np.array([a,-l,-.7]),(5.9,-.6,-1.1)); c0=np.r_[Rot.from_matrix(R).as_rotvec(),a,-l,-.7,np.log(f/1000)]
                r=least_squares(res,c0,x_scale=[.01]*3+[.4]*3+[.1],loss='soft_l1',f_scale=2,max_nfev=400)
                if b is None or r.cost<b.cost: b=r
    return b
b=solve(); v=b.x; log=[]; res(v,log); C=np.linalg.pinv(b.jac.T@b.jac); print('cost %.2f cam arm %.2f left %.2f Z %.2f f %.0f sd %s'%(b.cost,v[3],-v[4],v[5],np.exp(v[6])*1000,np.sqrt(np.diag(C))[3:6].round(2))); print('  ',' '.join(log)); c=np.r_[v[:7],0,0]
def skin(u):
    p,d=ray(c,u,W,H); n0=(p[1]-.75)/-d[1]; t=np.linspace(n0,n0*1.06,300); g=lambda s:(p+d*s)[1]-Y((p+d*s)[0],(p+d*s)[2]); G=np.array([g(s) for s in t]); i=np.where(np.sign(G[:-1])!=np.sign(G[1:]))[0]
    return p+d*brentq(g,t[i[0]],t[i[0]+1]) if len(i) else np.full(3,np.nan)
F=dict([('upper hinge plate fwd end',(236,1048)),('upper hinge plate top',(300,1022)),('upper hinge plate bottom',(300,1073)),('upper hinge slot aft end',(270,1048)),('screw 1',(250,995)),('screw 2',(310,990)),('screw 3',(259,1105)),('screw 4',(319,1102)),('lower hinge slot fwd',(282,1551)),('lower hinge slot aft',(307,1551)),('lower hinge slot top',(294,1530)),('lower hinge slot bottom',(294,1573)),('lower screw 1',(291,1492)),('lower screw 2',(352,1487)),
 ('door fwd edge at upper hinge',(340,1050)),('door fwd edge at lower hinge',(385,1551)),('door fwd edge at Y1370',(370,1370)),('door fwd edge at Y1750',(405,1750)),('door fwd top corner start',(322,790)),('fwd corner mid',(338,715)),('slant start',(400,645)),('slant mid',(780,400)),('slant end',(1160,155)),('top fwd',(1230,143)),('top aft',(1560,155)),('aft top corner mid',(1675,212)),('aft edge top',(1727,330)),('aft bend',(1712,850)),('aft slant 1',(1600,1180)),('aft slant 2',(1490,1445)),
 ('window top fwd corner',(1240,250)),('window top aft',(1500,255)),('window aft edge',(1585,500)),('window aft lower corner',(1540,768)),('window lower edge aft',(1500,785)),('window lower edge fwd',(590,915)),('window fwd-most',(470,810)),('window slant low',(500,770)),('window slant high',(1190,265)),
 ('recess fwd end',(1075,1115)),('recess aft end',(1405,1128)),('recess top',(1240,1080)),('recess bottom',(1240,1162)),('lever square end',(1345,1122)),('key lock',(1374,1127)),('arc placard',(1425,1115))])
S={}
for n,u in F.items():
    X=skin(A(*u)); S[n]=X; print('  %-30s arm %.3f left %.3f Z %.3f'%(n,X[0],X[1],X[2]))
X=skin(B(1233,727)); print('  cabin door fwd sight window     arm %.3f left %.3f Z %.3f'%tuple(X)); 
for n,u in (('TBM960 sticker fwd',(975,588)),('TBM960 sticker aft',(1133,588))): X=skin(B(*u)); print('  %-30s arm %.3f Z %.3f'%(n,X[0],X[2]))
np.save('pilote_ferme.npy',v)
