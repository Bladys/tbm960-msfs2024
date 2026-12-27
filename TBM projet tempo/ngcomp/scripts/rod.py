import sys, math
def load(p):
    f=open(p,'rb').read(); a=f.split(b'\n',3); w,h=map(int,a[1].split()); return w,h,a[3]
w,h,d=load(sys.argv[1])
def at(x,y): return d[int(round(y))*w+int(round(x))]
def runs(x,y0,y1,th=128):
    r=[];on=False
    for y in range(y0,y1):
        v=at(x,y)>=th
        if v and not on: s=y;on=True
        if not v and on: r.append((s,y-1));on=False
    if on: r.append((s,y1-1))
    return r
for x in range(1540,2010,30): print(x, runs(x,380,860))
