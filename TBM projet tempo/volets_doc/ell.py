import warnings, sys
warnings.filterwarnings("ignore")
import pymupdf as fitz, numpy as np
d=fitz.open("refs/pim960/pim960.pdf")
p=d[615]; G=p.get_drawings()
def pts(it,n=24):
    if it[0]=='l':
        a=np.array([it[1].x,it[1].y]); b=np.array([it[2].x,it[2].y]); t=np.linspace(0,1,2)[:,None]; return a*(1-t)+b*t
    if it[0]=='c':
        P=[np.array([q.x,q.y]) for q in it[1:5]]; t=np.linspace(0,1,n)[:,None]
        return (1-t)**3*P[0]+3*(1-t)**2*t*P[1]+3*(1-t)*t**2*P[2]+t**3*P[3]
def fit(P):
    c0=P.mean(0); s=np.abs(P-c0).max(); q=(P-c0)/s; x,y=q[:,0],q[:,1]
    D=np.c_[x*x,x*y,y*y,x,y]; k,res,_,_=np.linalg.lstsq(D,np.ones(len(x)),rcond=None)
    A,B,C,E,F=k; M=np.array([[A,B/2],[B/2,C]]); c=-np.linalg.solve(M,np.array([E,F])/2)
    k0=1+c@M@c; M=M/k0
    w,v=np.linalg.eigh(M); a=1/np.sqrt(w)  # semi axes
    return c0+c*s, a*s, np.degrees(np.arctan2(v[1],v[0])), M/s**2, np.abs(D@k-1).max()
if __name__=='__main__':
    for k in [int(v) for v in sys.argv[1].split(',')]:
        P=np.vstack([pts(it) for it in G[k]['items'] if it[0]=='c'])
        c,a,ang,M,e=fit(P)
        i=np.argmax(a); j=1-i
        print(k,'centre %.2f %.2f'%tuple(c),'demi-axes %.2f %.2f'%(a[i],a[j]),'rapport %.3f'%(a[j]/a[i]),'angle grand axe %.1f'%(ang[i]%180),'err %.3f'%e)
