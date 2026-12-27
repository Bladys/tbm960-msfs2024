import sys, numpy as np
from PIL import Image
g=np.array(Image.open(sys.argv[1]).convert('RGB')).astype(float).mean(2)
def edge(row,x0,x1,h=1):
    p=g[row-h:row+h+1,x0:x1].mean(0); d=np.diff(p); i=np.argmax(np.abs(d)); lo=max(0,i-3); hi=min(len(d),i+4)
    w=np.abs(d[lo:hi]); return x0+.5+(np.arange(lo,hi)*w).sum()/w.sum(), d[i]
np.set_printoptions(suppress=True,precision=2,linewidth=170)
print('piston G/D')
for y in range(402,556,12): print(y, edge(y,1404,1426), edge(y,1460,1482))
print('fut haut G (bord vers le fond)')
for y in range(150,312,12): print(y, edge(y,1390,1412), edge(y,1455,1485))
print('fut bas (bague)')
for y in range(318,392,8): print(y, edge(y,1386,1412))
print('collier')
for y in range(560,616,6): print(y, edge(y,1390,1410))
