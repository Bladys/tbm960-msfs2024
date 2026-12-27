from cuvette import *
from scipy.optimize import least_squares
def suit(a0,a1,s0,s1,quoi='min',bande=.12):
    """suit une ligne sombre ou claire dans le deroule, de proche en proche, a partir de (a0, s0) ; rend les pixels de la photo"""
    out=[]; x=s0
    for a in np.arange(a0,a1,2 if a1>a0 else -2):
        c=g[:,int(a-60)]; i0,i1=int((x-bande)*100),int((x+bande)*100); i0=max(i0,1); i1=min(i1,len(c)-2); k=i0+int(np.argmin(c[i0:i1]) if quoi=='min' else np.argmax(c[i0:i1])); 
        if k in (i0,i1-1): k=int(x*100)
        x=.6*x+.4*k/100; out.append((a,k/100,*pix(R[k],D[k],a)))
    return np.array(out)
def cale(P,nom):
    f=lambda v: np.concatenate([np.array(pix(v[0],v[1],a_))-0 for a_ in ()]) if 0 else None
    b=None
    for dd in np.linspace(-.3,2.2,251):
        rr=np.array([np.hypot(*au(x,y,dd)) for x,y in P[:,2:4]]); s_=rr.std()
        if b is None or s_<b[0]: b=(s_,dd,rr.mean())
    print('%-28s r %.3f  d %.2f  ecart-type %.3f in  sur %d points, angles %.0f a %.0f'%(nom,b[2],b[1],b[0],len(P),P[:,0].min(),P[:,0].max())); return b
sR=lambda r_: float(np.interp(-r_,-np.array([p[0] for p in PR]),s))
for nom,(aa,s0,quoi) in dict(sombre2=(180,sR(4.21),'min'),clair2=(180,sR(4.44),'max'),sombre1=(180,sR(4.60),'min'),clair3=(180,s[6]+.12,'max')).items():
    P=np.vstack([suit(aa,100,s0,0,quoi)[::-1],suit(aa+2,290,s0,0,quoi)]); print(nom,' '.join('%d:%.2f'%(a,x) for a,x in P[::6,:2])); cale(P,nom); m=(P[:,0]>125)&(P[:,0]<265); cale(P[m],nom+' 125-265')
# bord clair/sombre : gradient le plus fort sous la troisieme bande (entree de la zone sombre)
gy=np.gradient(gaussian_filter(G,(4,4)),axis=0); P=[]
for a in range(108,288,4):
    i0,i1=int(s[5]*100+5),int(s[8]*100+35); k=i0+int(np.argmin(gy[i0:i1,a-60])); P.append((a,k/100,*pix(R[k],D[k],a)))
P=np.array(P); print(' '.join('%d:%.2f'%(a,x) for a,x in P[::4,:2])); cale(P,'bord de la zone sombre'); cale(P[(P[:,0]>125)&(P[:,0]<265)],'bord de la zone sombre 125-265')
