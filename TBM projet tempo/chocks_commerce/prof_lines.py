import numpy as np, sys
from PIL import Image
for f,x0,x1,name in (('face_cat16.png',500,1300,'2016 catalogue'),('face_950.png',300,1000,'950150 photo')):
    a=np.asarray(Image.open(sys.argv[1]+'/'+f).convert('L'),float)[:,x0:x1]
    # follow the slight tilt: report min / max rows of the mean profile in several column blocks
    for k in range(0,x1-x0,200):
        p=a[:,k:k+200].mean(1); s=np.convolve(p,np.ones(5)/5,'same')
        mi=[i for i in range(6,len(s)-6) if s[i]==s[i-6:i+7].min() and s[max(0,i-15):i+15].max()-s[i]>6]
        ma=[i for i in range(6,len(s)-6) if s[i]==s[i-6:i+7].max() and s[i]-s[max(0,i-15):i+15].min()>6]
        print(name,x0+k,'dark',mi); print(' '*len(name),'    light',ma)
