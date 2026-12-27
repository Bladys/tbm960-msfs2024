import numpy as np
from PIL import Image
a=np.asarray(Image.open('v12.png').convert('RGB')).astype(float)
L=a.min(axis=2)   # min channel: blue tint of the skin shows as low red
H=L[:260]
def edge(col,frm,to,step):
    """walk from background to body, return subpixel position of 50% crossing"""
    y=frm; vals=[]
    bg=255.0
    ys=list(range(frm,to,step))
    v=[H[i,col] for i in ys]
    # first index where value < 225 (clearly body)
    for k in range(1,len(v)-2):
        if v[k]<228 and v[k+1]<228:
            inside=min(v[k:k+4])
            inside=max(inside,120) if inside<120 else inside
            th=(bg+inside)/2
            # find crossing around k
            for j in range(max(1,k-2),k+4):
                if v[j]<=th<=v[j-1] or (v[j]<=th and v[j-1]>th):
                    f=(v[j-1]-th)/(v[j-1]-v[j])
                    return ys[j-1]+step*f
            return float(ys[k])
    return np.nan
if __name__=='__main__':
    for x in range(18,604,4):
        t=edge(x,2,236,1); b=edge(x,236,2,-1)
        print(x,round(t,2),round(b,2))
