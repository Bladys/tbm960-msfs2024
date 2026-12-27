import sys, math
def load(p):
    f=open(p,'rb').read(); a=f.split(b'\n',3); w,h=map(int,a[1].split()); return w,h,a[3]
w,h,A=load(sys.argv[1]); w,h,G=load(sys.argv[2])
from collections import Counter
c=Counter(A[i] for i in range(0,len(A),7)); print('alpha levels',sorted(c.items(),key=lambda t:-t[1])[:12])
# profiles perpendicular to the retracted cylinder: axis from fixed lug (479,318) to rod eye (1414,696)
x0,y0,x1,y1=map(float,sys.argv[3].split(','))
L=math.hypot(x1-x0,y1-y0); ux,uy=(x1-x0)/L,(y1-y0)/L; nx,ny=-uy,ux
def v(buf,x,y):
    i,j=int(round(x)),int(round(y))
    return buf[j*w+i] if 0<=i<w and 0<=j<h else 0
for s in range(-90,int(L)+90,20):
    row=[]
    prev=None
    for t in range(-170,171):
        a=v(A,x0+ux*s+nx*t,y0+uy*s+ny*t)
        st=2 if a>250 else (1 if a>40 else 0)
        if st!=prev: row.append('%d:%s'%(t,'ABC'[st])); prev=st
    print(s,' '.join(row))
