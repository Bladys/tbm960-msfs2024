import numpy as np
from PIL import Image
a=np.asarray(Image.open('v13.png').convert('RGB')).astype(float)
L=a.min(axis=2)
def edge(row,frm,to,step):
    xs=list(range(frm,to,step)); v=[L[row,i] for i in xs]
    for k in range(1,len(v)-3):
        if v[k]<232 and v[k+1]<232:
            inside=max(min(v[k:k+4]),150)
            th=(255+inside)/2
            for j in range(max(1,k-2),k+5):
                if v[j]<=th<v[j-1]:
                    return xs[j-1]+step*(v[j-1]-th)/(v[j-1]-v[j])
            return float(xs[k])
    return np.nan
for y in range(108,624,4):
    # start from the outside close to the body
    lo=250 if y<290 or 372<y<555 else 250
    l=edge(y,lo,330,1); r=edge(y,395,300,-1)
    print(y,round(l,2),round(r,2),round(r-l,2),round((r+l)/2,2))
