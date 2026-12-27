import numpy as np
from PIL import Image
L=np.asarray(Image.open('v12.png').convert('RGB')).astype(float).min(axis=2)
def edge(row,frm,to,step):
    xs=list(range(frm,to,step)); v=[L[row,i] for i in xs]
    for k in range(1,len(v)-3):
        if v[k]<232 and v[k+1]<232:
            inside=max(min(v[k:k+4]),120); th=(255+inside)/2
            for j in range(max(1,k-2),k+5):
                if v[j]<=th<v[j-1]: return xs[j-1]+step*(v[j-1]-th)/(v[j-1]-v[j])
            return float(xs[k])
    return np.nan
for y in range(374,574,2):
    l=edge(y,250,316,1); r=edge(y,372,316,-1)
    print('%d %.1f %.1f w%.1f c%.1f'%(y,l,r,r-l,(r+l)/2),end='  |  ')
    if (y-374)%10==8: print()
