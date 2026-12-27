import math
# hand-picked points in the gridded crops; s = enlargement, k = px/mm (rim flange 165.1 mm), side = +1 left view, -1 right view
P={
'F-HAHF(EB237554)':dict(s=14,k=54.83/165.1,side=1,phi=1.7,e=6,ax=((115.58-60)*14,(213.19-55)*14),
  ct=[(1125,850),(1305,905)],cb=[(1065,1125),(1230,1165)],joint=[(1060,625),(1420,730)],
  uh=(995,728),lh=(828,1195),ap=(405,770),crear=[(1425,740),(1385,905)],casrear=[(1640,330),(1560,700)],
  rb1=(1680,360),rb2=(1632,520),red=(1630,620),boss=(1075,355),head_r=[(1290,1205),(1225,1410)],lug=(1285,1300)),
'F-HAHF(EB237651)':dict(s=14,k=55.49/165.1,side=1,phi=3.8,e=8,ax=((123.28-70)*14,(241.07-85)*14),
  ct=[(1065,790),(1225,845)],cb=[(985,1050),(1165,1100)],joint=[(960,560),(1410,665)],
  uh=(940,680),lh=(780,1155),ap=(318,728),crear=[(1370,665),(1320,840)],casrear=[(1570,270),(1500,660)],
  rb1=(1630,295),rb2=(1578,455),red=(1580,545),boss=(995,298),pin=(1785,770),screw=(1003,520)),
'N960DH':dict(s=14,k=57.67/165.1,side=1,phi=9.8,e=9,ax=((123.75-80)*14,(247.25-70)*14),
  ct=[(985,880),(1165,930)],cb=[(865,1245),(1050,1300)],joint=[(920,620),(1390,735)],
  uh=(893,745),lh=(677,1350),ap=(225,850),crear=[(1305,740),(1240,915)],casrear=[(1525,330),(1435,700)],
  rb1=(1600,335),rb2=(1540,510),red=(1525,615),boss=(925,335),pin=(1770,855),screw=(987,573),stripe=(912,555),lug=(1105,1460)),
'N961PG':dict(s=8,k=93.20/165.1,side=-1,phi=5,e=8,ax=((261.42-120)*8,(361.70-100)*8),
  ct=[(630,725),(825,680)],cb=[(715,1030),(905,975)],joint=[(440,550),(890,452)],
  uh=(908,552),lh=(1095,1068),ap=(1515,645),crear=[(505,555),(565,733)],casrear=[(345,130),(403,550)],
  rb1=(258,182),rb2=(313,347),red=(313,440),boss=(850,193),pin=(128,628),screw=(808,410),stripe=(868,390),
  head_r=[(660,1045),(725,1285)],lug=(665,1160)),
}
Lat=dict(uh=45,lh=45,ap=25,rb1=15,rb2=15,red=0,boss=0,pin=20,screw=45,stripe=35,lug=0,ax=47.5,ct=0,cb=0,joint=0,crear=0,casrear=0,head_r=0)
out={}
for n,q in P.items():
    s,k,sd=q['s'],q['k'],q['side']; ph=math.radians(q['phi']); e=math.radians(q['e'])
    def mm(p,L):   # -> forward, up in mm (arbitrary origin), lateral shift removed
        x=p[0]/s/k; y=p[1]/s/k
        fwd=-x if sd==1 else x
        fwd=fwd/math.cos(ph)+L*math.tan(ph); up=-y+L*math.sin(e)
        return fwd,up
    mid=lambda a: ((a[0][0]+a[1][0])/2,(a[0][1]+a[1][1])/2)
    T=mm(mid(q['ct']),0); B=mm(mid(q['cb']),0)
    d=math.hypot(T[0]-B[0],T[1]-B[1]); u=((B[0]-T[0])/d,(B[1]-T[1])/d)   # down the strut
    f=(-u[1],u[0]) if -u[1]>0 else (u[1],-u[0])                             # forward normal
    def leg(p,L):
        a=mm(p,L); v=(a[0]-T[0],a[1]-T[1]); return v[0]*f[0]+v[1]*f[1], v[0]*u[0]+v[1]*u[1]
    r={'lean':math.degrees(math.atan2(u[0],-u[1])),'chrome':d}
    A=mm(q['ax'],47.5)
    for key in q:
        if key in('s','k','side','phi','e','ct','cb'): continue
        L=Lat[key]
        if isinstance(q[key],list): v=[leg(p,L) for p in q[key]]; r[key]=v
        else: r[key]=leg(q[key],L)
    a=mm(q['uh'],45); b=mm(q['lh'],45); c=mm(q['ap'],25)
    r['hinge_dist']=math.dist(a,b); r['upper_link']=math.dist(a,c); r['lower_link']=math.dist(b,c)
    # joint line height on the strut axis
    (x1,y1),(x2,y2)=r['joint']; r['joint_on_axis']=y1+(0-x1)*(y2-y1)/(x2-x1)
    w=[mm(p,0) for p in q['ct']]; r['tube']=abs((w[1][0]-w[0][0])*f[0]+(w[1][1]-w[0][1])*f[1])
    w=[mm(p,0) for p in q['cb']]; r['tube2']=abs((w[1][0]-w[0][0])*f[0]+(w[1][1]-w[0][1])*f[1])
    r['axle_vs_head_top']=(r['ax'][0],r['ax'][1]-d)
    out[n]=r
keys=['lean','chrome','tube','tube2','hinge_dist','upper_link','lower_link','joint_on_axis','uh','lh','ap','ax','axle_vs_head_top','crear','casrear','rb1','rb2','red','pin','boss','screw','stripe','head_r','lug']
print('leg axes: (forward of strut axis, down the strut from the collar lower edge) mm')
for key in keys:
    print(key)
    for n in out:
        if key in out[n]:
            v=out[n][key]
            t='%.1f'%v if isinstance(v,float) else (' '.join('(%.0f,%.0f)'%w for w in v) if isinstance(v,list) else '(%.0f,%.0f)'%v)
            print('   %-18s %s'%(n,t))
for key in ('lean','chrome','tube','tube2','hinge_dist','upper_link','lower_link','joint_on_axis'):
    v=[o[key] for o in out.values()]; print('mean %-14s %.1f  range %.1f..%.1f'%(key,sum(v)/len(v),min(v),max(v)))
v=[o['hinge_dist']-o['chrome'] for o in out.values()]; print('hinge distance minus chrome',['%.0f'%x for x in v])
