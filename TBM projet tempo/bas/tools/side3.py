import sys,glob,os,numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from edges import *
TR=sys.argv[1]
g=gray(load(glob.glob(TR+'/webfetch-*-ay7sto.png')[0]))
S=5.2524
deg=lambda a:np.degrees(np.arctan(a))
def ln(p,q):
    (x1,y1),(x2,y2)=p,q
    return lambda y:(x1+(x2-x1)*(y-y1)/(y2-y1))
o=(440,800);s=7.0
P=lambda x,y:(o[0]+x/s,o[1]+y/s)
def rowfit(p,q,w,pol):
    c=ln(p,q); rows=range(int(np.ceil(min(p[1],q[1]))),int(max(p[1],q[1]))+1)
    e=line_edges_rows(g,rows,lambda y:c(y)-w,lambda y:c(y)+w+1,pol)
    a,b,n,r=robust(e[:,1],e[:,0],t=0.5); return a,b,n,r,len(e)
for nm,p,q,w,pol in [('chrome aft edge (white bg)',P(600,470),P(572,565),3,0),
                     ('barrel aft edge',P(683,290),P(672,350),3,0),
                     ('fork arm aft edge',P(523,700),P(483,860),3,0),
                     ('fork arm front edge',P(463,700),P(425,860),3,0),
                     ('fork head aft edge',P(585,580),P(572,645),3,0)]:
    r=rowfit(p,q,w,pol); print('%-28s slope %.4f ang %.2f deg n=%d/%d res=%.2f'%(nm,r[0],deg(r[0]),r[2],r[4],r[3]))
# key points in mm relative to tyre centre
cx,cy=503.12,927.49
pts={'axle cap centre (near side)':(433,903),'upper link pivot':(508,405),'link apex':(330,440),'lower link pivot':(456,577),
 'lever top':(700,300),'lever roller':(745,440),'fork head bottom aft':(568,645),'rotating head bottom (aft)':(618,466),
 'fixed ring lower edge aft':(662,410),'fixed ring lower edge front':(495,375),'door front lower corner':(410,265),'door front upper corner':(412,65)}
for k,(x,y) in pts.items():
    X,Y=P(x,y); print('%-30s aft %+7.1f mm  up %+7.1f mm'%(k,(X-cx)*S,(cy-Y)*S))
# doors
def colrun(x,y0,y1,th=215):
    v=g[y0:y1,x]; i=np.where(v<th)[0]; return (y0+i.min(),y0+i.max()) if len(i) else None
for x in [500,505,520,560,600,640,680,700,703,705,706,707,708]:
    print('col',x,colrun(x,800,860))
