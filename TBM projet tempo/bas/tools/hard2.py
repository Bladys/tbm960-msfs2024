import numpy as np
rk=14.5; r=np.radians(rk); c,s=np.cos(r),np.sin(r)
P=lambda a,f:(a*s-f*c, a*c+f*s)      # strut frame (a above axle, f forward of axis) -> airframe X aft, Z up from the static axle
RL=370.; ext=130.; T=(RL+334,47)
print('rake',rk,'RL',RL,'ext',ext)
fixed=[('trunnion axis',*T),('barrel top end',RL+380,0),('actuator lug bore',RL+194,54),('lamp pad upper hole',RL+92,59),('lamp pad lower hole',RL+54,59),('lever upper bolt',RL+93,-68),('lever lower bolt',RL+56,-68),('lever roller axis',RL+4,-122),('stop-block screw',RL+9,36),('fixed ring lower edge',RL,0)]
rot=[('upper link pivot',RL-28,50),('rotating head lower end',RL-44,0)]
mov=[('fork head top',254,0),('fork rear bolt',229,-41),('lower link pivot',224,56),('fork head bottom',203,0),('axle',0,0)]
for n,a,f in fixed+rot: print('%-26s s %5.0f f %5.0f | static X %6.0f Z %6.0f'%((n,a,f)+P(a,f)))
for n,a,f in mov: print('%-26s s %5.0f f %5.0f | static X %6.0f Z %6.0f | extended X %6.0f Z %6.0f'%((n,a,f)+P(a,f)+P(a-ext,f)))
L1,L2=138.,135.
def apex(st):
    U=np.array([RL-28,50.]); D=np.array([224.-st,56.]); d=np.linalg.norm(U-D)
    x=(L1**2-L2**2+d*d)/(2*d); h=np.sqrt(L1**2-x*x); u=(D-U)/d; n=np.array([-u[1],u[0]]); n=n if n[1]>0 else -n
    A=U+u*x+n*h; return d,h,A,P(*A)
for st in (-72,-40,0,33,63,100,130):
    d,h,A,q=apex(st); a1=np.degrees(np.arctan2(A[1]-50,(RL-28)-A[0])); a2=np.degrees(np.arctan2(A[1]-56,A[0]-(224-st)))
    print('ext %+4d chrome %3.0f spacing %4.0f apex ahead %4.0f  s %4.0f f %4.0f  X %5.0f Z %5.0f  link angles from axis %4.1f %4.1f'%(st,RL-44-254+st,d,h,A[0],A[1],q[0],q[1],a1,a2))
tx,tz=P(*T); ax,az=P(-ext,0); R=np.hypot(tx-ax,tz-az); a0=np.degrees(np.arctan2(tx-ax,tz-az))
belly=lambda X:621-(X+23)*np.tan(np.radians(1.2))
print('trunnion X %.0f Z %.0f, above belly %.0f, radius %.0f, line %.1f'%(tx,tz,tz-belly(tx),R,a0))
rot2=lambda p,sw:(tx+(p[0]-tx)*np.cos(np.radians(sw))+(tz-p[1])*np.sin(np.radians(sw)), tz-(tz-p[1])*np.cos(np.radians(sw))+(p[0]-tx)*np.sin(np.radians(sw)))
for clr in (0,15,30):
    th=0.
    for _ in range(60): X=tx+R*np.cos(th); th=np.arcsin((belly(X)+181+clr-tz)/R)
    sw=a0+90+np.degrees(th); print('clr',clr,'sweep %.1f stowed axle X %.0f Z %.0f tyre aft edge %.0f'%(sw,*rot2((ax,az),sw),rot2((ax,az),sw)[0]+181))
sw=109.
for n,a,f in fixed+rot: print('stowed %-26s X %6.0f Z %6.0f'%((n,)+rot2(P(a,f),sw)))
for n,a,f in mov: print('stowed %-26s X %6.0f Z %6.0f'%((n,)+rot2(P(a-ext,f),sw)))
print('stowed strut axis angle from horizontal (axle end up): %.1f'%(sw-rk-90))
l0=P(RL+194,54); l1=rot2(l0,sw); print('lug chord %.0f direction %.1f deg above horizontal aft'%(np.hypot(l1[0]-l0[0],l1[1]-l0[1]),np.degrees(np.arctan2(l1[1]-l0[1],l1[0]-l0[0]))))
for A in ((250,40),(300,60),(350,60),(400,80),(450,80),(500,100)):
    q=(tx+A[0],tz+A[1]-0); print('if aft pivot X %.0f Z %.0f: down %.0f up %.0f stroke %.0f'%(q[0],q[1],np.hypot(q[0]-l0[0],q[1]-l0[1]),np.hypot(q[0]-l1[0],q[1]-l1[1]),np.hypot(q[0]-l0[0],q[1]-l0[1])-np.hypot(q[0]-l1[0],q[1]-l1[1])))
