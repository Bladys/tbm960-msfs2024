import sys,glob,numpy as np
from PIL import Image
TR=sys.argv[1]
im=Image.open(glob.glob(TR+'/webfetch-*-ay7sto.png')[0]); a=np.asarray(im).astype(int); print(a.shape)
al=a[...,3]; print('alpha min/max',al.min(),al.max())
g=a[...,:3].mean(2)
# silhouettes against white: composite over white
c=g*al/255.+255*(1-al/255.)
m=c<200
# aircraft region rows
def ext(y0,y1,th=200):
    s=(c[y0:y1]<th).any(0); xs=np.where(s)[0]; return xs.min(),xs.max()
for y0,y1 in [(560,640),(600,700),(640,760),(700,800)]:
    print(y0,y1,ext(y0,y1))
rows=np.where((c<200).any(1))[0]; print('rows',rows.min(),rows.max())
cols=np.where((c[:900]<200).any(0))[0]; print('cols',cols.min(),cols.max())
