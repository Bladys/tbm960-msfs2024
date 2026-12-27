import sys, numpy as np
sys.path.insert(0, sys.argv[1]); sys.argv=[sys.argv[0]]+sys.argv[2:]
from pnp_aopa5 import *
p=np.load(sys.argv[1]); cov=np.load(sys.argv[2]); g=dict(zip(names,p))
rng=np.random.default_rng(1); w,V=np.linalg.eigh((cov+cov.T)/2); S=V@np.diag(np.sqrt(np.clip(w,0,None)))
smp=[p]+[p+S@rng.standard_normal(len(p)) for _ in range(300)]
def hitX(p,im,X): o,d=ray(p,im); t=(X-o[0])/d[0]; return o+t*d
def hitZ(p,im,Zf): 
    o,d=ray(p,im); t=(0-o[0])/d[0]
    for _ in range(30):
        X=o[0]+t*d[0]; t=(Zf(X)-o[2])/d[2]
    return o+t*d
def stat(fn):
    a=np.array([fn(q) for q in smp]); return a[0],a[1:].std(0)
def show(name,fn):
    m,s=stat(fn); print(f'{name:46s}',np.round(m,1),'+-',np.round(s,1))
ax=lambda Z:Z*np.tan(RK)
b=lambda q:q[names.index('dS')]*up
print('strut axis X at Z=540:',round(ax(540)),' dS vector',np.round(b(p),1))
print('--- widths at given X (mm): Y right+ ; name: Y1 Y2 Z')
def pair(name,X,i1,i2):
    show(name+f' [X={X}]',lambda q:np.array([hitX(q,i1,X)[1],hitX(q,i2,X)[1],hitX(q,i1,X)[1]-hitX(q,i2,X)[1],(hitX(q,i1,X)[2]+hitX(q,i2,X)[2])/2]))
print('                                                 Yleftimg Yrightimg width Z')
pair('fixed ring outer (incl. ears)',85,C(78,600),C(682,600))
pair('stop blocks inner edges',55,C(168,510),C(557,510))
pair('stop blocks outer edges',55,C(108,500),C(613,495))
pair('red index mark',50,C(331,470),C(414,470))
pair('rotating head lower ring',85,C(188,850),C(562,850))
pair('upper link arms outer',40,C(118,650),C(626,650))
pair('apex lower-link lug',-90,C(274,790),C(345,790))
pair('apex upper-link lug',-90,C(378,790),C(456,790))
pair('apex bolt stack total',-90,C(238,790),C(575,790))
pair('lower link legs outer',5,D(100,520),D(636,520))
pair('fork head pivot boss',5,D(218,520),D(515,520))
pair('fork head rim outer',55,Z(1920,4860,2.4)(32,590),Z(1920,4860,2.4)(1080,600))
pair('sealant ring at rim',55,Z(1920,4860,2.4)(203,610),Z(1920,4860,2.4)(858,610))
pair('window',-12,D(295,460),D(441,460))
pair('fork arm mid',40,E(772,500),E(1018,500))
pair('tyre grooves centres',-150,E(228,320),E(472,320))
pair('tyre centre rib',-150,E(245,320),E(457,320))
pair('tyre crown edges',-150,E(97,320),E(616,320))
pair('roller + cap',228,C(610,847),C(683,847))
for X in (85,95,105): pair('axle lug outer/inner face',X,A(565,640),A(715,640))
for X in (95,): 
    pair('actuator eye ring',X,A(413,640),A(524,640)); pair('spacer',X,A(536,640),A(565,640)); pair('outer washers/nut',X,A(363,640),A(410,640)); pair('lug far cheek starts behind lamp / shaft visible',X,A(735,640),A(895,640))
    show('eye ring height at X=95',lambda q:np.array([hitX(q,A(460,492),X)[2]-hitX(q,A(480,782),X)[2]]))
    show('shaft diameter at X=95',lambda q:np.array([hitX(q,A(760,572),X)[2]-hitX(q,A(760,695),X)[2],(hitX(q,A(760,572),X)[2]+hitX(q,A(760,695),X)[2])/2]))
for X in (45,60,75): pair('lamp clamp ring outer',X,(1829.8,2979),(2503.4,2979))
show('lamp centre at X=60 (Y,Z)',lambda q:hitX(q,(2166.6,2979),60)[1:])
print('--- belly / well (plane Z = 620 + shift, slope 1.2 deg)')
Zb=lambda q:(lambda X:621+b(q)[2]-(X-b(q)[0]+23)*np.tan(np.radians(1.2)))
for n,i in (('well aft-left corner',S2C) if False else ('well aft-left corner',Z(2350,3350,2)(740,800)),('well aft edge near centre',Z(2350,3350,2)(420,815)),('oval L front',M(520,722)),('oval L aft',M(300,833)),('oval L inboard end',M(215,820)),('oval L outboard end',M(585,735)),('oval R',L(650,740)),('louvre1 L outer',M(712,390)),('node yellow bolts L',(2487.8,3309)),('node yellow bolts R',(1566.6,3300.6)),('kink of L door lower edge',(2605,3615))):
    show(n,lambda q,i=i:hitZ(q,i,Zb(q))-b(q))
print('--- on left door plane (y = -wlL..-wu), lower edge')
def door(q,im):
    o,d=ray(q,im); y=-q[names.index('wlL')]; t=(y-o[1])/d[1]; return o+t*d-b(q)
show('kink apex on L door lip plane',lambda q:door(q,(2605,3615)))
show('teal lower corner on L door lip plane',lambda q:door(q,(2597,3890)))
show('L door inner-face end (rounded knob)',lambda q:door(q,(2543,3824)))
