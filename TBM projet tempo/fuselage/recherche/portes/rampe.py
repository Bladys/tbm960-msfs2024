import numpy as np
from interieur import *
W,H=1900,1214
Y=lambda a,z:Ysec(a,z)*kY
EDGE=np.array([(652,14),(612,72),(577,150),(548,240),(523,350),(505,460),(492,560),(482,660),(478,760),(478,870),(484,990),(490,1090),(497,1200)],float)   # outer skin edge of the opening, forward side, arm 5.900
R0=np.array([5.922,.658,-.624]); R1=np.array([5.914,1.074,-.899])
def res(v,log=None,pz=-.65):
    c=np.r_[v[:7],0,0]; r=[]
    zz2=np.linspace(-.06,-1.27,60); C=proj(c,np.array([[5.900,Y(5.900,z),z] for z in zz2]),W,H)
    for x,y in EDGE:
        d=np.interp(y,C[:,1],C[:,0])-x if C[-1,1]>C[0,1] else 500; r.append(d/4)
        if log is not None: log.append('%.0f:%.1f'%(y,d))
    u=proj(c,R0[None],W,H)[0]; r+=[(u[0]-485)/5,(u[1]-655)/5]
    L=proj(c,np.array([R0,R1]),W,H); y0=L[0,1]+(0-L[0,0])*(L[1,1]-L[0,1])/(L[1,0]-L[0,0]); r.append((y0-1030)/6)
    if log is not None: log.append('root %.1f %.1f  rail at x=0: %.1f'%(u[0]-485,u[1]-655,y0-1030))
    return np.array(r+[(v[3]-7.2)/.6,(-v[4]-1.2)/.5,(v[5]-pz)/.2,(v[6]-np.log(1.6))/.5])
def solve(**k):
    b=None
    for a in (6.8,7.4):
        for l in (.9,1.5):
            for f in (1300,2000):
                R=look(np.array([a,-l,-.6]),(4.5,.1,-.7)); c0=np.r_[Rot.from_matrix(R).as_rotvec(),a,-l,-.6,np.log(f/1000)]
                r=least_squares(res,c0,x_scale=[.02]*3+[.2]*3+[.1],loss='soft_l1',f_scale=2,max_nfev=300,kwargs=k)
                if b is None or r.cost<b.cost: b=r
    return b
PT=(('gooseneck pivot bushing',(576,642)),('tube root / end of the black arm',(485,655)),('slotted screw on the tube',(318,787)),('brass pivot 1',(449,867)),('brass pivot 2',(523,907)),('bar goes behind the trim',(600,942)),('bracket screw upper',(534,872)),('bracket lower screw',(537,975)),('ledge top inner corner',(679,601)),('trim inner lower edge',(690,1000)),('cable entry',(577,612)),('fwd strut ball socket at the frame',(700,30)))
for pz in (-.5,-.65,-.8):
    b=solve(pz=pz); v=b.x; log=[]; res(v,log,pz=pz); print('pz %.2f cost %.2f cam arm %.2f left %.2f Z %.2f f %.0f'%(pz,b.cost,v[3],-v[4],v[5],np.exp(v[6])*1000)); print('  ',' '.join(log)); c=np.r_[v[:7],0,0]
    for n,u in PT:
        p,d=ray(c,u,W,H); X=p+d*((5.925-p[0])/d[0]); print('    %-34s left %.3f Z %.3f'%(n,X[1],X[2]))
