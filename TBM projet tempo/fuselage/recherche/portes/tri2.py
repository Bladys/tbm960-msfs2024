import io,contextlib,numpy as np
with contextlib.redirect_stdout(io.StringIO()):
    from tri import *
def back(X,o,door='cab',fr=0):
    if door=='cab':
        y=q.YH*o['kY']; a0=np.array([q.HF[0],y,q.HF[1]]); a1=np.array([q.HA[0],y,q.HA[1]]); return q.rot(X,a0,a1,o['phi']*(1-fr))
    a0=np.array([3.844-o['dx'],q.Ysec(3.844,-.72)*o['kY']-o['dy'],-.72]); a1=np.array([3.874-o['dx'],q.Ysec(3.874,-1.02)*o['kY']-o['dy'],-1.02]); return q.rot(X,a0,a1,-o['psi']*(1-fr))
print('--- hooks on the free edge (open), then closed')
K=[tri('hook 1 (fwd)',x0=(6.2,1.4,.4),R=(555,280),H=(2334,759)),tri('hook 2',x0=(6.5,1.4,.4),R=(588.5,285.5),H=(2437.6,779.7)),tri('hook 3 (aft)',x0=(6.8,1.4,.4),R=(617.5,291),H=(2522.8,800.3))]
for i,X in enumerate(K): print('   closed hook',i+1,back(X,o4).round(3),' from door fwd edge %.3f'%(back(X,o4)[0]-5.9))
def plan(c,u,x,name):
    p,d=q.ray(cams[c],np.array(u,float)/(3.84 if c=='H' else 1)); X=p+d*((x-p[0])/d[0]); print('%-46s arm %.3f left %.3f Z %.3f'%(name,*X)); return X
print('--- cables')
u=plan('H',(2475,838),6.965,'aft cable at the door trim edge'); m=plan('H',(2452,960),6.965,'aft cable midway'); l=plan('H',(2424,1130),6.965,'aft jamb, below strut ball (pulley zone)')
u2=plan('H',(2167,815),5.945,'fwd cable at the door band'); m2=plan('H',(2149.5,940),5.945,'fwd cable at the hinge seal')
print('   aft cable door end, closed door',back(u,o4).round(3),'  fwd cable door end, closed',back(u2,o4).round(3))
print('--- wedge (fairing part on the door)')
w1=tri('wedge outer front corner',x0=(5.95,1.7,.6),F=(665,251.5),R=(530.3,253),H=(2293.5,663.5)); print('   closed',back(w1,o4).round(3))
w2=tri('wedge aft end',x0=(6.7,1.5,.5),F=(690,281),R=(616,283),H=(2527,783)); print('   closed',back(w2,o4).round(3))
print('--- pilot door'); 
b1=tri('4-screw bracket on door aft edge',x0=(3.4,1.35,-.6),F=(485.8,395.5),H=(1417,1126),R=(302,390.5)); print('   closed',back(b1,o4,'pil').round(3))
b2=tri('upper latch slot on door aft edge',x0=(3.4,1.35,-.3),F=(496,363),H=(1435.5,1025),R=(301.3,364.5)); print('   closed',back(b2,o4,'pil').round(3))
onskin('R',(678.1,406.8),'close button N330KT ?'); onskin('H',(2513,1169),'close button F-HAHF')
onskin('R',(556,451),'platform front edge fwd (if on skin)'); onskin('R',(592,452),'platform front edge aft (if on skin)')
for y in (.62,.68,.72): 
    p,d=q.ray(cams['R'],np.array((574,451.),float)); X=p+d*((y-p[1])/d[1]); print('platform front edge if left=%.2f:'%y,X.round(3))
for y in (.80,.86,.92):
    p,d=q.ray(cams['R'],np.array((571.5,473.4),float)); X=p+d*((y-p[1])/d[1]); print('intermediate tread nosing if left=%.2f:'%y,X.round(3))
