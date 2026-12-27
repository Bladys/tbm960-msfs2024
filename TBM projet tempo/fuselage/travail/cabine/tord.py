# tord.py rendu.png sortie.png : applique au rendu cam=n17 (1720 x 980) la distorsion de la photo guide_p17 (1524 x 854)
import sys, json, numpy as np
from PIL import Image
g=json.load(open("cam_n17.json")); im=np.asarray(Image.open(sys.argv[1]).convert("RGB"),float); y,x=np.mgrid[0:854,0:1524].astype(float); a,b=x-762-g["cx"],y-427-g["cy"]; s=np.ones_like(a)
for _ in range(15): s=1/(1+g["k"]*(a*a+b*b)*s*s/762.**2)
u=860+g["cx"]+a*s; v=490+g["cy"]+b*s; u=np.clip(u,0,1718.9); v=np.clip(v,0,978.9); i,j=u.astype(int),v.astype(int); u=(u-i)[...,None]; v=(v-j)[...,None]
r=(im[j,i]*(1-u)+im[j,i+1]*u)*(1-v)+(im[j+1,i]*(1-u)+im[j+1,i+1]*u)*v; Image.fromarray(r.astype(np.uint8)).save(sys.argv[2])
