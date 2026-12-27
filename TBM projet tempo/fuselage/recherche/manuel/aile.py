import numpy as np
from PIL import Image
M=np.asarray(Image.open('v13.png').convert('RGB')).astype(float).min(axis=2)
def vedge(x,frm,to,step):
    ys=list(range(frm,to,step)); v=[M[i,x] for i in ys]
    for k in range(1,len(v)-3):
        if v[k]<225 and v[k+1]<225:
            th=(255+max(min(v[k:k+4]),0 if step>0 else 60))/2
            for j in range(max(1,k-3),k+5):
                if v[j]<=th<v[j-1]: return ys[j-1]+step*(v[j-1]-th)/(v[j-1]-v[j])
            return float(ys[k])
    return np.nan
LE=[];TE=[]
for x in list(range(30,276,12))+list(range(356,600,12)):
    LE.append((x,vedge(x,240,345,1))); TE.append((x,vedge(x,420,330,-1)))
LE=np.array(LE);TE=np.array(TE)
for a,b in zip(LE,TE): print(int(a[0]),round(a[1],2),round(b[1],2),round(b[1]-a[1],2),end=' | ')
print()
xc=314.55
for nm,A in (('LE',LE),('TE',TE)):
    d=np.abs(A[:,0]-xc); m=(d>45)&(d<230)&~np.isnan(A[:,1])
    k=np.polyfit(d[m],A[m,1],1); print(nm,'y = %.3f + %.5f*d'%(k[1],k[0]),'rms',np.sqrt(np.mean((np.polyval(k,d[m])-A[m,1])**2)))
    if nm=='LE': kl=k
    else: kt=k
b2=(343.11749-50.01849)*2.08495/2
T=10.736/510.1
for bb,lab in ((b2,'span with winglets'),(b2*12.18/12.833,'without winglets')):
    d=np.linspace(0,bb,2001); c=np.polyval(kt,d)-np.polyval(kl,d)
    A=np.trapezoid(c,d); mac=np.trapezoid(c*c,d)/A; xle=np.trapezoid(c*np.polyval(kl,d),d)/A
    print(lab,'root chord %.3f tip %.3f MAC %.3f m, MAC LE from tip %.3f m => tip arm %.3f ; area %.2f m2'%(c[0]*T,c[-1]*T,mac*T,(xle-109.8)*T,4.392-(xle-109.8)*T,2*A*T*T))
