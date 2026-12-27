import math, sys
src=open(sys.argv[1]).read().replace('\nmain()\n','\n'); ns={}; exec(compile(src,'rimfit','exec'),ns); fit=ns['fit']; resid=ns['resid']
A=lambda p:(50+p[0]/9,230+p[1]/9); B=lambda p:(50+p[0]/9,365+p[1]/9)
inb=[A(p) for p in [(1040,72),(980,115),(935,180),(895,260),(865,340),(850,450),(845,560),(848,680),(855,800),(870,900),(890,1010),(915,1130)]]+\
    [B(p) for p in [(930,30),(960,150),(1000,250),(1045,370),(1080,480),(1130,600),(1190,720),(1255,835),(1330,920),(1400,985),(1470,1030),(1530,1048)]]
opn=[A(p) for p in [(1160,340),(1100,360),(1060,400),(1025,460),(1005,540),(998,640),(1000,760),(1010,880),(1020,1000)]]+\
    [B(p) for p in [(1030,50),(1055,150),(1080,250),(1110,350),(1155,450),(1200,560),(1255,660),(1320,740),(1385,810),(1480,875),(1560,920)]]
out=[A(p) for p in [(400,180),(270,270),(215,350),(150,520),(135,650),(133,800),(142,950),(168,1150)]]+\
    [B(p) for p in [(180,50),(225,220),(290,450),(370,660),(480,870),(560,970),(700,1110),(750,1150)]]
E={}
for n,p in (('inboard rim edge',inb),('opening',opn),('outboard rim edge',out)):
    e=fit(p); r=resid(e,p); sd=math.sqrt(sum(q*q for q in r)/len(r)); a,b=sorted((2*e['a'],2*e['b']))
    E[n]=(e['cx'],e['cy'],a,b)
    print('%-18s centre (%.1f,%.1f) minor %.1f major %.1f ratio %.3f rms %.2f'%(n,e['cx'],e['cy'],a,b,a/b,sd), {k:round(v,2) for k,v in e.items()})
i,o,u=E['inboard rim edge'],E['opening'],E['outboard rim edge']
print('opening / eye outside diameter = %.3f (maker picture 0.70/0.88 = 0.795)'%(o[3]/i[3]))
print('centre shift inboard -> outboard edge %.1f px = %.3f of eye diameter'%(math.dist(i[:2],u[:2]),math.dist(i[:2],u[:2])/i[3]))
