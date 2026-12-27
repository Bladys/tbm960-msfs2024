import numpy as np, sys
from scipy.optimize import least_squares
sys.path.insert(0,'.')
import pose4 as q
v=np.load('pose4.npy'); w=np.load('pose5.npy'); cams=dict(R=v[:9],F=v[9:18],H=w[:9]); o4=dict(zip(q.KEYS,v[18:])); o5=dict(zip(q.KEYS,w[9:]))
sig=dict(R=1.0,F=1.0,H=.7)
def tri(name,x0=(6.2,.6,-.6),**obs):
    ob={k:(np.array(p,float)/(3.84 if k=='H' else 1)) for k,p in obs.items()}
    f=lambda X:np.concatenate([(q.proj(cams[k],X[None])[0]-p)/sig[k] for k,p in ob.items()]+[(X-np.array(x0))/3.])
    r=least_squares(f,np.array(x0,float)); X=r.x; C=np.linalg.pinv(r.jac.T@r.jac); e={k:(q.proj(cams[k],X[None])[0]-p).round(1).tolist() for k,p in ob.items()}
    print('%-34s arm %.3f left %.3f Z %.3f  (+-%s)  above ground %.2f  err px %s'%(name,*X,np.sqrt(np.diag(C)).round(3),X[2]+2.30,e)); return X
print('--- struts')
a=tri('fwd strut, frame ball',R=(551.2,344.2),F=(565.8,334.3),H=(2120,968))
b=tri('fwd strut, door ball',x0=(5.95,1,.2),R=(547.3,301.5),F=(584.8,293.8),H=(2154,810))
c=tri('aft strut, door ball',x0=(6.9,.6,.1),F=(615.7,321.3),H=(2414,903))
d=tri('aft strut, frame ball',x0=(6.9,.6,-.5),R=(645.4,391),H=(2420.5,1103))
print('fwd strut open length %.3f'%np.linalg.norm(a-b),' aft strut open length %.3f'%np.linalg.norm(c-d))
g=tri('fwd strut, cylinder/rod joint',x0=(5.95,.8,.1),R=(549,318),F=(574.3,312.6),H=(2139.5,885)); print('  cylinder part %.3f rod part %.3f'%(np.linalg.norm(a-g),np.linalg.norm(b-g)))
h=tri('aft strut, cylinder/rod joint',x0=(6.95,.6,-.2),R=(648,357),H=(2416.5,1010)); print('  cylinder part %.3f rod part %.3f'%(np.linalg.norm(c-h),np.linalg.norm(d-h)))
# lengths of the struts with the door closed: bring door balls back
yh=q.YH
for nm,B,A,oo in (('fwd',b,a,o4),('aft',c,d,o4)):
    k=dict(oo); y=q.YH*k['kY']; a0=np.array([q.HF[0],y,q.HF[1]]); a1=np.array([q.HA[0],y,q.HA[1]])
    for fr in (1,.75,.5,.25,0):
        P=q.rot(B,a0,a1,k['phi']*(1-fr)); print('  %s strut length, door open %3d %% (%.0f deg): %.3f'%(nm,fr*100,np.degrees(k['phi'])*fr,np.linalg.norm(P-A)),' door ball',P.round(3))
print('--- hand rail'); p=tri('rail pivot',R=(545.2,387.9),F=(579.3,381.5),H=(2134.5,1116)); e=tri('rail free end',x0=(6.2,1,-.8),R=(533.3,416.7),F=(612.8,411),H=(2175.5,1206)); print('rail length %.3f'%np.linalg.norm(p-e),'direction',((e-p)/np.linalg.norm(p-e)).round(3))
print('--- stairs')
t1=tri('bottom tread nosing, fwd end',x0=(6.1,1,-1.8),R=(550,499.5),H=(2241,1474)); t2=tri('bottom tread nosing, aft end',x0=(6.5,1,-1.8),R=(583.2,501),H=(2333,1472)); print('nosing length %.3f'%np.linalg.norm(t1-t2))
m1=tri('riser lower edge, fwd end',x0=(6.1,.9,-1.6),R=(554.6,487.2),H=(2211,1433)); m2=tri('riser lower edge, aft end',x0=(6.5,.9,-1.6),R=(586,488.8),H=(2306,1433)); print('riser length %.3f'%np.linalg.norm(m1-m2))
n1=tri('riser middle hole centre',x0=(6.3,.9,-1.6),R=(571,484),H=(2244.5,1417.5)); n0=tri('riser fwd hole centre',x0=(6.2,.9,-1.6),R=(561,483),H=(2214.5,1418)); print('hole pitch %.3f'%np.linalg.norm(n1-n0))
print('--- stowed footstep (pilot door)')
s1=tri('footstep foot, fwd',x0=(3.95,.6,-1.1),R=(379.5,428.5),H=(1534,1263)); s2=tri('footstep foot, aft',x0=(4.1,.6,-1.1),R=(389.8,428.8),H=(1565,1264)); s3=tri('footstep top, fwd',x0=(3.95,.6,-.8),R=(381.2,406),H=(1534.5,1178)); s4=tri('footstep top, aft',x0=(4.1,.6,-.8),R=(390.6,406),H=(1571,1179.5))
print('width foot %.3f top %.3f height %.3f'%(np.linalg.norm(s1-s2),np.linalg.norm(s3-s4),np.linalg.norm((s1+s2)/2-(s3+s4)/2)))
print('--- pilot door rings, door open position and frame'); r1=tri('ring on door edge',x0=(3.5,1.2,-1),F=(485.5,434.7),H=(1461.5,1245.5)); 
P=q.pilot  # bring ring back to the closed position
a0=np.array([3.844-o4['dx'],q.Ysec(3.844,-.72)*o4['kY']-o4['dy'],-.72]); a1=np.array([3.874-o4['dx'],q.Ysec(3.874,-1.02)*o4['kY']-o4['dy'],-1.02]); print('  closed position',q.rot(r1,a0,a1,-o4['psi']).round(3))
def onskin(c,u,name):
    p,d=q.ray(cams[c],np.array(u,float)/(3.84 if c=='H' else 1)); t=np.linspace(5,25,8001); X=p+d*t[:,None]; s=np.array([abs(x[1])-q.Ysec(x[0],x[2]) for x in X[::10]]); i=np.where(np.diff(np.sign(s))<0)[0]
    if len(i): x=X[::10][i[0]]; print('  %-40s arm %.3f left %.3f Z %.3f (skin)'%(name,*x)); return x
onskin('H',(1692,1207),'ring on frame of pilot opening'); onskin('H',(2513,1169),'close button F-HAHF'); onskin('R',(687.5,412),'?')
onskin('H',(1613,972),'latch receptacle 1 slanted frame'); onskin('H',(1530,1034),'latch receptacle 2 slanted frame'); onskin('F',(633.5,379.0),'?')
