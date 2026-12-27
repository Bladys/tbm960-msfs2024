# radial edge search around a centre, then least-squares ellipse fit (axis-aligned plus tilt)
import sys, math
def load(p):
    f=open(p,'rb').read(); a=f.split(b'\n',3); w,h=map(int,a[1].split()); return w,h,a[3]
def bil(d,w,h,x,y):
    if x<0 or y<0 or x>=w-1 or y>=h-1: return None
    i=int(x); j=int(y); u=x-i; v=y-j; k=j*w+i
    return (d[k]*(1-u)+d[k+1]*u)*(1-v)+(d[k+w]*(1-u)+d[k+w+1]*u)*v
def solve(A,b):
    n=len(b); M=[r[:]+[b[i]] for i,r in enumerate(A)]
    for c in range(n):
        p=max(range(c,n),key=lambda r:abs(M[r][c])); M[c],M[p]=M[p],M[c]
        for r in range(n):
            if r!=c:
                f=M[r][c]/M[c][c]
                for k in range(c,n+1): M[r][k]-=f*M[c][k]
    return [M[i][n]/M[i][i] for i in range(n)]
def fit(pts):
    # A x^2 + B xy + C y^2 + D x + E y = 1, with centred coordinates
    mx=sum(p[0] for p in pts)/len(pts); my=sum(p[1] for p in pts)/len(pts)
    S=[[0]*5 for _ in range(5)]; t=[0]*5
    for x,y in pts:
        x=(x-mx)/50; y=(y-my)/50; v=[x*x,x*y,y*y,x,y]
        for i in range(5):
            t[i]+=v[i]
            for j in range(5): S[i][j]+=v[i]*v[j]
    A,B,C,D,E=solve(S,t)
    den=4*A*C-B*B; x0=(B*E-2*C*D)/den; y0=(B*D-2*A*E)/den
    F=1+A*x0*x0+B*x0*y0+C*y0*y0
    # half extents along image x and y
    hx=math.sqrt(F*C/(A*C-B*B/4)); hy=math.sqrt(F*A/(A*C-B*B/4))
    th=0.5*math.atan2(B,A-C); c=math.cos(th); s=math.sin(th)
    l1=A*c*c+B*c*s+C*s*s; l2=A*s*s-B*c*s+C*c*c
    a=math.sqrt(F/l1); b=math.sqrt(F/l2)
    return dict(cx=x0*50+mx,cy=y0*50+my,hx=hx*50,hy=hy*50,a=a*50,b=b*50,th=math.degrees(th))
def resid(e,pts):
    th=math.radians(e['th']); c=math.cos(th); s=math.sin(th); r=[]
    for x,y in pts:
        X=x-e['cx']; Y=y-e['cy']; u=(X*c+Y*s)/e['a']; v=(-X*s+Y*c)/e['b']
        q=math.hypot(u,v); r.append((q-1)*(e['a']+e['b'])/2)
    return r
def main():
    p,cx,cy,r0,r1,sign=sys.argv[1],*map(float,sys.argv[2:6]),int(sys.argv[6])
    rng=[tuple(map(float,s.split(':'))) for s in sys.argv[7].split(',')]
    asp=float(sys.argv[8]) if len(sys.argv)>8 else 1.0
    w,h,d=load(p); pts=[]
    for k in range(0,360,3):
        if not any(a<=k<=b for a,b in rng): continue
        t=math.radians(k); best=None; r=r0
        while r<=r1:
            x=cx+r*math.cos(t)*asp; y=cy-r*math.sin(t)
            a=bil(d,w,h,x-1.2*math.cos(t),y+1.2*math.sin(t)); b=bil(d,w,h,x+1.2*math.cos(t),y-1.2*math.sin(t))
            if a is not None and b is not None:
                g=(b-a)*sign
                if best is None or g>best[0]: best=(g,x,y)
            r+=0.2
        if best and best[0]>8: pts.append((best[1],best[2]))
    for it in range(6):
        e=fit(pts); rs=resid(e,pts); sd=math.sqrt(sum(q*q for q in rs)/len(rs))
        n=[p for p,q in zip(pts,rs) if abs(q)<max(0.6,2.0*sd)]
        if len(n)==len(pts) or len(n)<12: break
        pts=n
    print('n=%d rms=%.2f px centre=(%.2f,%.2f) width=%.2f height=%.2f axes=%.2f/%.2f tilt=%.1f'%(len(pts),sd,e['cx'],e['cy'],2*e['hx'],2*e['hy'],2*e['a'],2*e['b'],e['th']))
main()
