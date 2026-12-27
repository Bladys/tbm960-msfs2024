import numpy as np
r=np.radians(15.0); c,s=np.cos(r),np.sin(r)
# strut frame: a = mm along the strut above the axle, f = mm forward of the strut axis -> airframe: X aft, Z up, origin static axle
P=lambda a,f:(a*s-f*c, a*c+f*s)
RL=366.; ext=130.; T=(RL+333,44)
show=lambda n,a,f:print('%-34s along %5.0f fwd %5.0f  ->  X aft %6.1f  Z up %6.1f'%((n,a,f)+P(a,f)))
for n,a,f in (('trunnion axis',*T),('actuator lug bore',RL+192,50),('lamp pad upper hole',RL+90,59),('lamp pad lower hole',RL+53,59),('lever upper bolt',RL+92,-68),('lever lower bolt',RL+56,-68),('lever roller axis',RL+4,-122),('stop-block screw',RL+9,36),('ring lower edge',RL,0),('upper link pivot',RL-28,50),('rotating head lower end',RL-44,0),('fork head top',254,0),('fork rear bolt',229,-41),('lower link pivot',224,56),('fork head bottom',203,0)): show(n,a,f)
tx,tz=P(*T); ax,az=P(-ext,0); R=np.hypot(tx-ax,tz-az); a0=np.degrees(np.arctan2(tx-ax,tz-az))
print('extended axle X %.0f Z %.0f  radius %.0f  line %.1f deg forward of vertical'%(ax,az,R,a0))
belly=lambda X:621-(X+23)*np.tan(np.radians(1.2))
print('trunnion above belly skin %.0f'%(tz-belly(tx)))
for clr in (0,10,20,30):
    th=0.
    for _ in range(50):
        X=tx+R*np.cos(th); th=np.arcsin((belly(X)+181+clr-tz)/R)
    print('clearance',clr,'stowed axle X %.0f Z %.0f  sweep %.1f deg  tyre aft edge %.0f'%(tx+R*np.cos(th),tz+R*np.sin(th),a0+90+np.degrees(th),tx+R*np.cos(th)+181))
print('furthest aft reach of the tyre during the swing %.0f'%(tx+R+181))
rx,rz=P(RL+4,-122); rr=np.hypot(rx-tx,rz-tz); ang=np.degrees(np.arctan2(rx-tx,tz-rz)); 
for sw in (105,109,112): t=np.radians(ang+sw); print('lever roller at sweep',sw,'X %.0f Z %.0f (radius %.0f)'%(tx+rr*np.sin(t),tz-rr*np.cos(t),rr))
lx,lz=P(RL+192,50); rl=np.hypot(lx-tx,lz-tz); an=np.degrees(np.arctan2(lx-tx,tz-lz)); t=np.radians(an+109); print('actuator lug radius %.0f; down (%.0f, %.0f) up (%.0f, %.0f)'%(rl,lx,lz,tx+rl*np.sin(t),tz-rl*np.cos(t)))
