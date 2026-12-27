import sys,glob,os,numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from edges import *
g=gray(load(glob.glob(sys.argv[1]+'/webfetch-*-ay7sto.png')[0]))
S=5.2524; cx=503.12; cy=927.49
def lower_edge(x,y0,y1,th=215):
    v=g[y0:y1,x]; i=np.where(v<th)[0]
    if not len(i): return None
    i=i.max()
    if i+1>=len(v): return None
    a,b=v[i],v[i+1]; return y0+i+(th-a)/(b-a)
def fit(xs,y0,y1,name):
    p=[(x,lower_edge(x,y0,y1)) for x in xs]; p=np.array([q for q in p if q[1] is not None],float)
    k=np.polyfit(p[:,0],p[:,1],1); r=np.abs(np.polyval(k,p[:,0])-p[:,1])
    print(name,'slope deg %.2f'%np.degrees(np.arctan(k[0])),'max res %.2f'%r.max(),'first',p[0],'last',p[-1],'n',len(p))
fit(range(560,700,5),825,848,'door lower edge')
fit(range(720,900,5),790,850,'belly aft of door')
fit(range(300,440,5),760,830,'belly forward of door')
# door top/bottom at front edge
for x in (500,502,505,510):
    v=g[795:850,x]; print('col',x,[int(t) for t in v])
pts=[]
for y in range(925,975):
    row=g[y,1060:1125]; i=np.where(row<130)[0]
    if len(i) and i.max()+1<len(row):
        i=i.max(); a,b=row[i],row[i+1]; pts.append((1060+i+(130-a)/(b-a),y))
print('near main tyre right edge',[(round(float(a),1),b) for a,b in pts[::6]])
