import sys,os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from widths import *
g=gray(load(f('63ocux')))
# rough wheel centre search from dark blob near the gear crop
y0,y1,x0,x1=2330,2900,4480,4980
sub=g[y0:y1,x0:x1]; m=sub<45
ys,xs=np.where(m); print('dark blob x',np.percentile(xs,[1,50,99])+x0,'y',np.percentile(ys,[1,50,99])+y0)
