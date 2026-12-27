import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from edges import *
TR=sys.argv[1]
import glob
def f(s): return glob.glob(TR+'/webfetch-*-'+s+'.jpg')[0]
def ln(p,q):
    (x1,y1),(x2,y2)=p,q
    return lambda y:(x1+(x2-x1)*(y-y1)/(y2-y1))
def lnx(p,q):
    (x1,y1),(x2,y2)=p,q
    return lambda x:(y1+(y2-y1)*(x-x1)/(x2-x1))
def rowfit(g,p,q,w,pol):
    c=ln(p,q); rows=range(int(min(p[1],q[1])),int(max(p[1],q[1]))+1)
    e=line_edges_rows(g,rows,lambda y:c(y)-w,lambda y:c(y)+w,pol)
    a,b,n,r=robust(e[:,1],e[:,0]); return a,b,n,r,len(e)
def colfit(g,p,q,w,pol,step=1):
    c=lnx(p,q); cols=range(int(min(p[0],q[0])),int(max(p[0],q[0]))+1,step)
    e=line_edges_cols(g,cols,lambda x:c(x)-w,lambda x:c(x)+w,pol)
    a,b,n,r=robust(e[:,0],e[:,1]); return a,b,n,r,len(e)
deg=lambda a:np.degrees(np.arctan(a))
# --- N961PG, crop 3x origin (4480,2330)
g=gray(load(f('63ocux')))
o=(4480,2330);s=3.0
P=lambda x,y:(o[0]+x/s,o[1]+y/s)
print('N961PG (right profile; + = lower end toward image right = nose)')
for nm,p,q,w,pol in [('chrome left',P(480,555),P(508,645),5,0),('chrome right',P(550,535),P(578,630),5,0),
                     ('barrel left(aft)',P(356,345),P(388,455),5,0),('fork head left',P(495,670),P(512,745),5,0)]:
    r=rowfit(g,p,q,w,pol); print('  %-18s slope %.4f  ang %.2f deg  n=%d/%d res=%.2f'%(nm,r[0],deg(r[0]),r[2],r[4],r[3]))
for nm,p,q,w,pol in [('door lower edge',P(5,322),P(650,316),5,0)]:
    r=colfit(g,p,q,w,pol); print('  %-18s slope %.4f  ang %.2f deg (+ = descends to image right) n=%d/%d res=%.2f'%(nm,r[0],deg(r[0]),r[2],r[4],r[3]))
# --- F-HAHF crop 5x origin (700,1300) of 3840 wide image
g=gray(load(f('hyurkj')))
o=(700,1300);s=5.0
print('F-HAHF (left profile; - = lower end toward image left = nose)')
for nm,p,q,w,pol in [('chrome left',P(700,548),P(684,622),4,0),('chrome right',P(767,548),P(740,626),4,0),
                     ('barrel aft edge',P(890,350),P(862,470),4,0),
                     ('fork arm left',P(640,720),P(562,985),4,0),('fork arm right',P(707,720),P(628,985),4,0)]:
    r=rowfit(g,p,q,w,pol); print('  %-18s slope %.4f  ang %.2f deg  n=%d/%d res=%.2f'%(nm,r[0],deg(r[0]),r[2],r[4],r[3]))
for nm,p,q,w,pol in [('door lower edge',P(540,318),P(1395,348),4,0),('door upper edge',P(545,62),P(1395,85),4,0)]:
    r=colfit(g,p,q,w,pol); print('  %-18s slope %.4f  ang %.2f deg  n=%d/%d res=%.2f'%(nm,r[0],deg(r[0]),r[2],r[4],r[3]))
