import sys,glob,os,numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from edges import *
g=gray(load(glob.glob(sys.argv[1]+'/webfetch-*-cno8kj.jpg')[0]))
m=g<200; cols=np.where(m[600:760].any(0))[0]; print('span px',cols.min(),cols.max(),cols.max()-cols.min()+1,'mm/px (wing plane)',12833./(cols.max()-cols.min()+1))
for y in range(900,1012,6):
    r=np.where(g[y,1140:1230]<110)[0]; print(y,(r.min()+1140,r.max()+1140) if len(r) else None)
