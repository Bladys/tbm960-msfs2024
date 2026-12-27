import math, sys
src=open(sys.argv[1]).read().replace('\nmain()\n','\n'); ns={}; exec(compile(src,'rimfit','exec'),ns); fit=ns['fit']; resid=ns['resid']
def tr(o,s): return lambda p:(o[0]+p[0]*s,o[1]+p[1]*s)
R2=tr((1180,510),1/7); R3=tr((1400,420),1/7); R4=tr((640,130),1/7); R5=tr((400,220),1/8); R6=tr((1320,590),1/8); R7=tr((1980,660),1.04/8); R1=tr((600,290),1/7)
S={
 'ret lug bearing':[R5(p) for p in [(700,360),(560,410),(480,480),(400,590),(350,710),(325,840),(325,940),(350,1040),(400,1130),(480,1195),(560,1212),(640,1200),(720,1160),(785,1110),(940,630),(910,520),(860,440),(790,385)]],
 'ret rear section ring':[R1(p) for p in [(770,210),(640,240),(520,320),(420,430),(350,560),(300,700),(283,860),(285,1000),(310,1110),(380,1220),(460,1285),(560,1310)]],
 'ret front section edge':[R2(p) for p in [(680,152),(560,190),(440,270),(330,370),(250,480),(180,600),(130,720),(103,880),(112,1020),(180,1200),(270,1300),(400,1345),(560,1310),(660,1240),(960,470),(925,340),(850,230),(760,175)]],
 'ret nose edge':[R2(p) for p in [(880,470),(760,505),(650,600),(570,710),(522,820),(508,930),(525,1060),(590,1180),(700,1240),(790,1225),(850,1190),(1062,655),(1010,545),(960,490)]],
 'ret eye bearing':[R6(p) for p in [(640,368),(520,410),(440,500),(395,610),(388,720),(410,850),(460,980),(540,1120),(640,1230),(740,1300),(860,1335),(980,1310),(1060,1230),(1105,1110),(1115,980),(1090,830),(1030,680),(940,540),(820,430),(730,385)]],
 'ext lug bearing':[R4(p) for p in [(250,635),(300,565),(350,510),(420,450),(480,425),(535,415),(600,430),(650,465),(700,530),(730,600),(745,660)]],
 'ext front section edge':[R3(p) for p in [(720,145),(600,190),(480,270),(380,370),(290,490),(225,630),(190,760),(178,900),(190,1030),(230,1150),(280,1240),(380,1295),(460,1308),(560,1290),(650,1245),(715,1200),(985,440),(950,320),(900,240),(840,180),(780,155)]],
 'ext nose edge':[R3(p) for p in [(870,450),(770,490),(680,580),(620,690),(585,800),(575,920),(590,1030),(640,1140),(720,1195),(800,1190),(895,1145),(1102,630),(1060,535),(990,455)]],
 'ext eye bearing':[R7(p) for p in [(980,413),(850,445),(760,520),(705,640),(688,760),(710,900),(770,1060),(870,1200),(1000,1310),(1190,1362),(1320,1335),(1410,1250),(1460,1120),(1470,1000),(1440,850),(1370,690),(1260,540),(1130,450)]],
}
E={}
for n,p in S.items():
    e=fit(p); r=resid(e,p); sd=math.sqrt(sum(q*q for q in r)/len(r)); a,b=sorted((2*e['a'],2*e['b'])); E[n]=(e['cx'],e['cy'],a,b)
    print('%-24s centre=(%.1f,%.1f) minor=%.1f major=%.1f ratio=%.3f rms %.2f'%(n,e['cx'],e['cy'],a,b,a/b,sd))
def ax(a,b,p):
    ux,uy=b[0]-a[0],b[1]-a[1]; L=math.hypot(ux,uy); return ((p[0]-a[0])*ux+(p[1]-a[1])*uy)/L
rl,re=E['ret lug bearing'],E['ret eye bearing']; el,ee=E['ext lug bearing'],E['ext eye bearing']
# lug of the extended one is only half seen: use the shape of the other one, placed by its top arc
print('image distances: retracted %.1f, extended %.1f (extended lug from a half-seen ring)'%(math.dist(rl[:2],re[:2]),math.dist(el[:2],ee[:2])))
for c in (0.00010,0.00012,0.00014,0.00016,0.00018):
    X=lambda s: s/(1+c*s)
    rf=ax(rl,re,E['ret front section edge']); rn=ax(rl,re,E['ret nose edge']); rL=math.dist(rl[:2],re[:2]); rr=ax(rl,re,E['ret rear section ring'])
    ef=ax(el,ee,E['ext front section edge']); en=ax(el,ee,E['ext nose edge']); eL=math.dist(el[:2],ee[:2])
    k=(X(rn)/X(en)+X(rf)/X(ef))/2
    D=[E['ret rear section ring'][3]/(1+c*rr),E['ret front section edge'][3]/(1+c*rf)]
    th=math.asin(sum(E[q][2]/E[q][3] for q in ('ret rear section ring','ret front section edge','ret nose edge'))/3)
    d=sum(D)/2
    print('c=%.5f closed %.0f extended %.0f ratio %.3f | rear/front dia %.1f/%.1f | closed length = %.2f x large dia (axis %.0f deg out of plane)'%(c,X(rL),k*X(eL),k*X(eL)/X(rL),D[0],D[1],X(rL)/math.cos(th)/d,math.degrees(th)))
    B=lambda n,s,q: E[n][3]/(1+c*s)/d
    print('     in large diameters: nose %.2f, lug bearing %.2f, eye bearing %.2f, front edge at %.2f, nose end at %.2f, rear ring at %.2f'%(B('ret nose edge',rn,0),B('ret lug bearing',0,0),B('ret eye bearing',rL,0),X(rf)/math.cos(th)/d,X(rn)/math.cos(th)/d,X(rr)/math.cos(th)/d))
