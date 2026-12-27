import io,contextlib,numpy as np
with contextlib.redirect_stdout(io.StringIO()):
    from tri4 import *
    A_=tri('fwd strut, frame ball',R=(551.2,344.2),F=(565.8,334.3),H=(2120,968)); B_=tri('fwd strut, door ball',x0=(5.95,1,.2),R=(547.3,301.5),F=(584.8,293.8),H=(2154,810))
    C_=tri('aft strut, door ball',x0=(6.9,.6,.1),F=(615.7,321.3),H=(2414,903)); D_=tri('aft strut, frame ball',x0=(6.9,.6,-.5),R=(645.4,391),H=(2420.5,1103))
o=o4; tot=np.degrees(o['phi']); print('total %.1f deg'%tot)
pul_a=np.array([6.965,.599,-.636]); u=np.array([6.965,.877,.308])
print('door angle: fwd strut len, aft strut len, aft cable free length, free-edge fwd corner left/Z')
for a in range(0,111,10):
    a=min(a,tot); fr=a/tot; P1=back(B_,o,'cab',fr); P2=back(C_,o,'cab',fr); P3=back(u,o,'cab',fr); E=back(q.cabin(5.9,q.ZL,o),o,'cab',fr)
    print('%5.1f  %.3f  %.3f  %.3f   %.2f / %.2f'%(a,np.linalg.norm(P1-A_),np.linalg.norm(P2-D_),np.linalg.norm(P3-pul_a),E[1],E[2]))
fine=[(a,np.linalg.norm(back(B_,o,'cab',a/tot)-A_)) for a in np.arange(0,60,1.)]; print('fwd strut shortest at %.0f deg: %.3f m'%min(fine,key=lambda t:t[1]))
y=q.YH*o['kY']; print('hinge axis: arm %.2f left %.3f Z %.3f -> arm %.2f left %.3f Z %.3f'%(q.HF[0],y,q.HF[1],q.HA[0],y,q.HA[1]))
print('pilot axis: arm %.3f left %.3f Z -0.72 -> arm %.3f left %.3f Z -1.02'%(3.844-o['dx'],q.Ysec(3.844,-.72)*o['kY']-o['dy'],3.874-o['dx'],q.Ysec(3.874,-1.02)*o['kY']-o['dy']))
print('strut balls relative to hinge axis (left,Z) closed/open:'); 
for n,X in (('fwd door ball',B_),('aft door ball',C_)):
    c=back(X,o); print('  ',n,'closed',c.round(3),'open',X.round(3),'radius %.3f'%np.hypot(X[1]-y,X[2]+.046))
for x in (6.30,6.32): plan('R',(571.7,473.5),x,'intermediate tread nosing centre, plane arm %.2f'%x)
for x in (6.30,): plan('R',(574,451),x,'platform front edge centre, plane arm %.2f'%x)
# pilot door open positions
for n,z in (('aft edge top (arm 4.637, Z -0.23)',(4.637,-.23)),('aft edge bend (4.637,-0.575)',(4.637,-.575)),('front lower corner (3.95,-1.16)',(3.95,-1.16)),('lowest aft (4.335,-1.11)',(4.335,-1.11))): print('pilot',n,'-> open',q.pilot(*z,o).round(3))
