import sys,glob,os,numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from edges import *
TR=sys.argv[1]
g=gray(load(glob.glob(TR+'/webfetch-*-ay7sto.png')[0]))
print(g.shape)
# overall extents with threshold on rows of spinner tip and tail tip
m=(g<215)
m[989:]=False
cols=np.where(m.any(0))[0]; print('length px',cols.min(),cols.max(),cols.max()-cols.min()+1)
S=10736./(cols.max()-cols.min()+1); print('mm/px',S)
# tyre: horizontal extents per row (dark <110)
def runs(y,x0,x1,th=120):
    r=np.where(g[y,x0:x1]<th)[0]
    return (r.min()+x0,r.max()+x0) if len(r) else None
best=[]
for y in range(893,960):
    r=runs(y,455,555)
    if r: best.append((y,)+r)
best=np.array(best)
# circle fit on outer edge points using subpixel threshold 128 left & right
pts=[]
for y in range(900,955):
    row=g[y]
    # left: first crossing below 150 from x=460
    xs=np.arange(460,520); v=row[460:520]; i=np.where(v<150)[0]
    if len(i):
        i=i[0]
        if i>0:
            a,b=v[i-1],v[i]; pts.append((460+i-1+(a-150)/(a-b),y))
    xs=np.arange(500,545); v=row[500:545]; i=np.where(v<150)[0]
    if len(i):
        i=i[-1]
        if i+1<len(v):
            a,b=v[i],v[i+1]; pts.append((500+i+(150-a)/(b-a),y))
pts=np.array(pts)
A=np.c_[2*pts,np.ones(len(pts))]; b=(pts**2).sum(1)
for _ in range(5):
    s,_,_,_=np.linalg.lstsq(A,b,rcond=None); cx,cy=s[0],s[1]; R=np.sqrt(s[2]+cx*cx+cy*cy)
    d=np.abs(np.hypot(pts[:,0]-cx,pts[:,1]-cy)-R); k=d<max(0.6,2*np.median(d)); pts=pts[k]; A=A[k]; b=b[k]
print('tyre circle c=(%.2f,%.2f) R=%.2f px D=%.1f mm n=%d res=%.2f'%(cx,cy,R,2*R*S,len(pts),d.mean()))
bot=np.where(g[:,int(cx)]<120)[0]; bot=bot[(bot>930)&(bot<989)]; print('tyre bottom row',bot.max(), 'flattening mm',(cy+R-bot.max())*S)
# main wheels
for x0,x1 in [(960,1110)]:
    for y in range(930,985,6):
        print(y, runs(y,x0,x1,110))
