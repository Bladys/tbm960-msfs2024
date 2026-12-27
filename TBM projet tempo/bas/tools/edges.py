import sys, numpy as np
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
def load(p):
    return np.asarray(Image.open(p).convert('RGB')).astype(float)
def gray(a):
    return a@np.array([.299,.587,.114])
def line_edges_rows(g, rows, xa, xb, pol):
    """for each row find strongest horizontal gradient between xa(row), xb(row); pol +1 dark->light, -1 light->dark, 0 any"""
    out=[]
    for y in rows:
        x0=int(round(xa(y))); x1=int(round(xb(y)))
        seg=g[y-1:y+2, x0:x1].mean(0)
        k=np.convolve(seg,[1,1,0,-1,-1],'same')/2.0
        k[:3]=0;k[-3:]=0
        if pol<0: k=-k
        if pol==0: k=np.abs(k)
        i=int(np.argmax(k))
        if k[i]<=0: continue
        if 0<i<len(k)-1:
            d=k[i-1]-2*k[i]+k[i+1]
            o=0.5*(k[i-1]-k[i+1])/d if d!=0 else 0
        else: o=0
        out.append((x0+i+o,y,k[i]))
    return np.array(out)
def line_edges_cols(g, cols, ya, yb, pol):
    out=[]
    for x in cols:
        y0=int(round(ya(x))); y1=int(round(yb(x)))
        seg=g[y0:y1, x-1:x+2].mean(1)
        k=np.convolve(seg,[1,1,0,-1,-1],'same')/2.0
        k[:3]=0;k[-3:]=0
        if pol<0: k=-k
        if pol==0: k=np.abs(k)
        i=int(np.argmax(k))
        if k[i]<=0: continue
        if 0<i<len(k)-1:
            d=k[i-1]-2*k[i]+k[i+1]
            o=0.5*(k[i-1]-k[i+1])/d if d!=0 else 0
        else: o=0
        out.append((x,y0+i+o,k[i]))
    return np.array(out)
def robust(u,v,it=6,t=1.0):
    """fit v=a*u+b robustly"""
    m=np.ones(len(u),bool)
    for _ in range(it):
        A=np.c_[u[m],np.ones(m.sum())]
        s,_,_,_=np.linalg.lstsq(A,v[m],rcond=None)
        r=np.abs(v-(s[0]*u+s[1]))
        th=max(t,2.0*np.median(r[m]))
        m2=r<th
        if (m2==m).all(): break
        m=m2
    return s[0],s[1],m.sum(),np.abs(v[m]-(s[0]*u[m]+s[1])).mean()
