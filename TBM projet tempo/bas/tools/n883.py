import sys,glob,os,numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from edges import *
TR=sys.argv[1]
def f(s): return glob.glob(TR+'/webfetch-*-'+s+'.jpg')[0]
deg=lambda a:np.degrees(np.arctan(a))
def ln(p,q):
    (x1,y1),(x2,y2)=p,q
    return lambda y:(x1+(x2-x1)*(y-y1)/(y2-y1))
def lnx(p,q):
    (x1,y1),(x2,y2)=p,q
    return lambda x:(y1+(y2-y1)*(x-x1)/(x2-x1))
def rowfit(g,p,q,w,pol):
    c=ln(p,q); rows=range(int(min(p[1],q[1])),int(max(p[1],q[1]))+1)
    e=line_edges_rows(g,rows,lambda y:c(y)-w,lambda y:c(y)+w,pol); a,b,n,r=robust(e[:,1],e[:,0]); return a,b,n,r,len(e)
def colfit(g,p,q,w,pol,step=1):
    c=lnx(p,q); cols=range(int(min(p[0],q[0])),int(max(p[0],q[0]))+1,step)
    e=line_edges_cols(g,cols,lambda x:c(x)-w,lambda x:c(x)+w,pol); a,b,n,r=robust(e[:,0],e[:,1]); return a,b,n,r,len(e)
def circle(g,cx,cy,R,a0,a1,w=6,th=None):
    pts=[]
    for t in np.radians(np.arange(a0,a1,2)):
        rs=np.arange(R-w,R+w,0.25); xs=cx+rs*np.cos(t); ys=cy+rs*np.sin(t)
        x0=np.floor(xs).astype(int); y0=np.floor(ys).astype(int); fx=xs-x0; fy=ys-y0
        v=g[y0,x0]*(1-fx)*(1-fy)+g[y0,x0+1]*fx*(1-fy)+g[y0+1,x0]*(1-fx)*fy+g[y0+1,x0+1]*fx*fy
        d=np.convolve(v,np.r_[np.ones(4),-np.ones(4)]/4,'same'); d[:4]=0; d[-4:]=0; i=np.argmax(d)
        pts.append((xs[i],ys[i]))
    pts=np.array(pts)
    for _ in range(6):
        A=np.c_[2*pts,np.ones(len(pts))]; b=(pts**2).sum(1); s=np.linalg.lstsq(A,b,rcond=None)[0]; R1=np.sqrt(s[2]+s[0]**2+s[1]**2)
        d=np.abs(np.hypot(pts[:,0]-s[0],pts[:,1]-s[1])-R1); k=d<max(0.5,2*np.median(d)); 
        if k.all(): break
        pts=pts[k]
    return s[0],s[1],R1,len(pts),d.mean()
g=gray(load(f('zghx7s'))); o=(560,1400); s=4.5
P=lambda x,y:(o[0]+x/s,o[1]+y/s)
print('N883CA TBM 850 left profile, image',g.shape)
c0=P(408,1030); c=circle(g,c0[0],c0[1],217/4.5,-180,20); print('tyre upper arc c=(%.1f,%.1f) R=%.2f D=%.1f n=%d res=%.2f'%(c[0],c[1],c[2],2*c[2],c[3],c[4]))
D=2*c[2]
for nm,p,q,w,pol in [('chrome aft edge',P(576,590),P(528,735),4,0),('chrome front edge',P(527,590),P(485,735),4,0),
                     ('fork arm aft',P(490,830),P(440,1005),4,0),('fork arm front',P(430,830),P(383,1005),4,0),('barrel aft',P(662,425),P(640,515),4,0)]:
    r=rowfit(g,p,q,w,pol); print('  %-18s ang %.2f deg n=%d/%d res=%.2f'%(nm,deg(r[0]),r[2],r[4],r[3]))
for nm,p,q,w,pol in [('door lower edge',P(700,412),P(1630,464),4,0)]:
    r=colfit(g,p,q,w,pol,2); print('  %-18s ang %.2f deg n=%d/%d res=%.2f'%(nm,deg(r[0]),r[2],r[4],r[3]))
ax=P(385,1048)
K={'upper pivot':(490,535),'apex':(352,612),'lower pivot':(412,762),'fork head bottom aft':(528,818),'rotating head bottom aft':(592,583),'ring lower aft':(640,528),'roller':(708,558),'door front low':(385,388),'door aft low (left)':(1647,464),'door front top':(393,222),'right door aft':(1715,455),'belly aft':(1722,290)}
for k,(x,y) in K.items():
    X,Y=P(x,y); print('  %-26s aft %+.3f D  up %+.3f D'%(k,(X-ax[0])/D,(ax[1]-Y)/D))
