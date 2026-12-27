import numpy as np
from interieur import *
from scipy.optimize import brentq
W,H=1080,1920
Y=lambda a,z:Ysec(a,z)*kY
FJ=np.array([(276.5,577.4),(258.8,611),(250,646.5),(244,684.7),(239.7,725.9),(236.8,761.2),(234.4,814),(233.8,917),(236.2,999.4),(238.2,1031.8),(240.6,1067)]); AJ=np.array([(831.8,549.4),(830.3,578.8),(828,637.6),(825.3,702.4),(822.4,749.4),(819.4,799.4),(817,849.4),(814,902.4),(809,960),(807.5,1000),(803,1080),(800,1130)])
def res(v,log=None,wb=1.):
    c=np.r_[v[:7],0,0]; r=[]
    P=lambda a,z:proj(c,np.array([[a,Y(a,z),z]]),W,H)[0]
    def add(n,e,s):
        r.append(e/s)
        if log is not None: log.append('%s %.1f'%(n,e))
    for n,a,b,xl,xr,yt,yb in (('W2',5.456,5.725,45.6,165.,612.6,766.5),('W3',6.225,6.494,402.4,547.,601.,769.4)):
        add(n+'f',P(a,-.345)[0]-xl,3); add(n+'a',P(b,-.345)[0]-xr,3); add(n+'t',P((a+b)/2,-.197)[1]-yt,3); add(n+'b',P((a+b)/2,-.513)[1]-yb,3)
    for z in (-.12,-.2,-.3,-.4,-.5,-.6,-.7,-.8,-.9,-1.0,-1.1):
        u=P(5.900,z); add('F%.1f'%-z,u[0]-np.interp(u[1],FJ[:,1],FJ[:,0]),3); u=P(6.986,z); add('A%.1f'%-z,u[0]-np.interp(u[1],AJ[:,1],AJ[:,0]),3)
    u=P(v[7],-.754); add('btx',u[0]-1009.7,3); add('bty',u[1]-932.4,3); r.append((v[7]-7.304)/.012*wb)
    return np.array(r)
def solve(**k):
    b=None
    for a in (5.8,6.4,7.0):
        for l in (1.8,2.6):
            for f in (900,1400):
                R=look(np.array([a,-l,-.6]),(6.5,-.6,-.7)); c0=np.r_[Rot.from_matrix(R).as_rotvec(),a,-l,-.6,np.log(f/1000),7.304]
                r=least_squares(res,c0,x_scale=[.02]*3+[.2]*3+[.1,.01],loss='soft_l1',f_scale=2,max_nfev=300,kwargs=k)
                if b is None or r.cost<b.cost: b=r
    return b
b=solve(); v=b.x; log=[]; res(v,log); print('cost %.2f cam arm %.2f left %.2f Z %.2f f %.0f button arm %.3f'%(b.cost,v[3],-v[4],v[5],np.exp(v[6])*1000,v[7])); print('  ',' '.join(log)); c=np.r_[v[:7],0,0]
def skin(u,off=0.):
    p,d=ray(c,u,W,H); t=np.linspace(.6,6,400); g=lambda s:(p+d*s)[1]-Y((p+d*s)[0],(p+d*s)[2])-off
    G=np.array([g(s) for s in t]); i=np.where(np.sign(G[:-1])!=np.sign(G[1:]))[0]
    return p+d*brentq(g,t[i[0]],t[i[0]+1]) if len(i) else np.full(3,np.nan)
print('SKIN POINTS (arm, left, Z); a = distance aft of the forward joint')
for n,u in (('sight window upper fwd',(277.4,811.8)),('sight window aft, handle level',(761.2,858.2)),('sight window lower 1',(336.8,1028)),('sight window lower 2',(590,1043)),('sight window lower 3',(750.6,1052.4)),('recess fwd end',(371.2,896)),('recess aft end',(550.6,903)),('recess top fwd',(385,880)),('recess bottom fwd',(385,911)),('recess top aft',(540,884)),('recess bottom aft',(540,917.5)),('key lock',(385.3,896.5)),('lever pivot disc',(409.4,897)),('lever free end',(545.6,902)),('arc placard',(562.6,899.4)),('small dot ahead of the door',(214,935.3)),('close button',(1009.7,932.4)),('button ring left',(996.5,932)),('button ring right',(1023,932)),('window bottom check',(480,769.4)),('fairing top edge at fwd joint',(243.5,1078.8)),('fairing top edge mid',(520,1130)),('fairing tip',(708.2,1180.3)),('jog start',(235.3,1164)),('jog end',(258.8,1190)),('bottom joint aft corner',(786,1180.3)),('bottom joint',(740,1187.6)),('aft corner start',(798,1149.4)),('hinge strip fwd end',(338.2,546)),('hinge strip aft end',(787.6,535)),('mark on aft joint',(819.4,780.3))):
    X=skin(u); print('  %-32s arm %.3f  left %.3f  Z %.3f   a %.3f'%(n,X[0],X[1],X[2],X[0]-5.900))
print('FAIRING (surface assumed 0.07 m proud of the skin)')
for n,u in (('screw u1',(247,1105.3)),('screw u2',(303.8,1120.6)),('screw u3',(366.5,1131.8)),('screw u4',(429.4,1143)),('screw u5',(492.4,1152.4)),('screw u6',(590.6,1167)),('screw l1',(239.7,1161.8)),('screw l2',(270.6,1163.5)),('screw l3',(390.6,1179.4)),('screw l4',(549.7,1181)),('screw bottom',(259.7,1228)),('lower edge at joint',(249.4,1252)),('lower edge mid',(400,1228)),('lower edge aft',(558.8,1205.3))):
    X=skin(u,.07); print('  %-32s arm %.3f  left %.3f  Z %.3f   a %.3f'%(n,X[0],X[1],X[2],X[0]-5.900))
np.save('ferme.npy',v)
