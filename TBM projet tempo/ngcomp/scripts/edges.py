# strongest brightness steps along a line, averaged over a few parallel lines
import sys, math
def load(p):
    f=open(p,'rb').read(); a=f.split(b'\n',3); w,h=map(int,a[1].split()); return w,h,a[3]
def bil(d,w,h,x,y):
    i=int(x); j=int(y); u=x-i; v=y-j; k=j*w+i
    return (d[k]*(1-u)+d[k+1]*u)*(1-v)+(d[k+w]*(1-u)+d[k+w+1]*u)*v
w,h,d=load(sys.argv[1]); half=float(sys.argv[2])
for spec in sys.argv[3:]:
    name,c=spec.split('='); x0,y0,x1,y1=map(float,c.split(','))
    L=math.hypot(x1-x0,y1-y0); ux,uy=(x1-x0)/L,(y1-y0)/L; nx,ny=-uy,ux
    n=int(L/0.25); prof=[]
    for i in range(n+1):
        s=i*0.25; v=0; m=0
        k=-half
        while k<=half+1e-6:
            v+=bil(d,w,h,x0+ux*s+nx*k,y0+uy*s+ny*k); m+=1; k+=0.5
        prof.append(v/m)
    g=[0]*len(prof)
    for i in range(3,len(prof)-3): g[i]=(prof[i+3]-prof[i-3])/1.5
    pk=[]
    for i in range(3,len(g)-3):
        if abs(g[i])>=6 and abs(g[i])==max(abs(q) for q in g[max(0,i-5):i+6]): pk.append((i*0.25,g[i]))
    print(name,'len=%.1f'%L,' '.join('%.2f(%+.0f)'%q for q in pk))
