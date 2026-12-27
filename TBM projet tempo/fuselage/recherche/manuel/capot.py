import numpy as np
from PIL import Image
b=np.asarray(Image.open('v13.png').convert('RGB')).astype(int)
for y in range(140,186,2):
    row=b[y]; 
    def ok(x):
        r,g,bl=row[x]; return abs(bl-r)<16 and 120<r<232
    l=314
    while ok(l): l-=1
    r=314
    while ok(r): r+=1
    print(y,l+1,r-1,(r-l)/2, [tuple(row[l]),tuple(row[l+1])],[tuple(row[r-1]),tuple(row[r])])
