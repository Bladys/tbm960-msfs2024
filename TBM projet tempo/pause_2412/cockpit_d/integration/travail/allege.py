# mesure ce que perdrait chaque carte exterieure ramenee de 4096 a 2048 : ecart quadratique moyen et 99,9 pour cent, sur 255
import sys, os, glob, re, time
sys.path[:0]=["H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/integration"]
import numpy as np
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
R="H:/TBM 980/TBM 960/TBM projet tempo/avion/projet/paquet/PackageSources/SimObjects/Airplanes/Rays_TBM960_Nez/attachments/Rays/"
for p in sorted(glob.glob(R+"*/texture/*.png")):
    f=os.path.basename(p); s=f[:-4].rsplit("_",1)[-1]
    if s not in ("COMP","NORM","ALBD"): continue
    im=Image.open(p)
    if im.size[0]!=4096: continue
    t=time.time(); a=np.asarray(im.convert("RGB")).astype(np.int16); r=np.zeros((2048,2048,3),np.float32)
    for i in (0,1):
        for j in (0,1): r+=a[i::2,j::2]
    r/=4; e=np.maximum.reduce([np.abs(a[i::2,j::2]-r).max(-1) for i in (0,1) for j in (0,1)]); q=np.sqrt(np.mean([((a[i::2,j::2]-r)**2).mean() for i in (0,1) for j in (0,1)]))
    print("%-34s ecart moyen %.2f ; 1 point sur 100 au-dela de %3.0f ; 1 sur 1000 au-dela de %3.0f"%(f,q,np.percentile(e[::2,::2],99),np.percentile(e[::2,::2],99.9)),flush=True)
