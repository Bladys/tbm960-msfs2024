import math, importlib.util, sys
src=open(sys.argv[1]).read().replace('\nmain()\n','\n'); ns={}; exec(compile(src,'rimfit','exec'),ns); fit=ns['fit']; resid=ns['resid']
def R2(p): return (1180+p[0]/7,510+p[1]/7)
def R1(p): return (600+p[0]/7,290+p[1]/7)
rings={
 'front section, front edge':[R2(p) for p in [(680,152),(560,190),(440,270),(330,370),(250,480),(180,600),(130,720),(103,880),(112,1020),(180,1200),(270,1300),(400,1345),(560,1310),(660,1240),(960,470),(925,340),(850,230),(760,175)]],
 'nose collar, front edge':[R2(p) for p in [(880,470),(760,505),(650,600),(570,710),(522,820),(508,930),(525,1060),(590,1180),(700,1240),(790,1225),(850,1190),(1062,655),(1010,545),(960,490)]],
 'rear section, thin ring':[R1(p) for p in [(770,210),(640,240),(520,320),(420,430),(350,560),(300,700),(283,860),(285,1000),(310,1110),(380,1220),(460,1285),(560,1310)]],
 'rear section, front edge':[R1(p) for p in [(1140,335),(1300,360),(1410,425),(1480,520),(1525,625),(1220,1440),(1130,1480),(1010,1503),(900,1480),(790,1420)]],
}
for n,p in rings.items():
    e=fit(p); r=resid(e,p); sd=math.sqrt(sum(q*q for q in r)/len(r))
    a,b=sorted((2*e['a'],2*e['b']))
    print('%-28s centre=(%.1f,%.1f) minor=%.1f major=%.1f ratio=%.3f -> axis %.1f deg out of the picture plane, rms %.2f px, tilt %.1f'%(n,e['cx'],e['cy'],a,b,a/b,math.degrees(math.asin(a/b)),sd,e['th']))
