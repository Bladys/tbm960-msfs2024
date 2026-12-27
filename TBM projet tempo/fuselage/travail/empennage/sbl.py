# sbl.py vue [vue ...] : photo a gauche, rendu a droite, contours du rendu sur la photo -> ref/q4.jpg
import sys, json, numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
Image.MAX_IMAGE_PIXELS=None; J=json.load(open("cams.json")); SRC={"bl":"../../recherche/empennage/photos/bl7c0508_orig.jpg","nx":"../../recherche/empennage/photos/aero25_833_960.jpg","p2":"../../recherche/empennage/photos/n2pd_4210_3840.jpg","ri":"../../recherche/empennage/photos/riat19_orig.jpg","ds":"../../recherche/empennage/photos/dfbnv_sep_orig.jpg","g45":"../../recherche/empennage/g960/p45_1.png","g06":"../../recherche/empennage/g960/p06_2.png"}; L=[]; L0=int(next((a.split("=")[1] for a in sys.argv[1:] if a.startswith("larg=")),950))
for v in [a for a in sys.argv[1:] if "=" not in a]:
    q=J["vues"][v]; r=Image.open("vues/r_%s.png"%v).convert("RGB"); w=L0; h=int(w*q["h"]/q["w"]); p=Image.open(SRC[q["photo"]]).convert("RGB").transform((w,h),Image.EXTENT,(q["x0"],q["y0"],q["x0"]+q["w"],q["y0"]+q["h"]),Image.BICUBIC); r=r.resize((w,h),Image.LANCZOS)
    g=np.asarray(r).astype(float).mean(-1); g=gaussian_filter(g,.7); e=np.hypot(*np.gradient(g)); m=e>max(3.2,np.percentile(e,93)); a=np.asarray(p).copy(); a[m]=(.35*a[m]+.65*np.array([0,255,60])).astype(np.uint8); L.append((p if "trois=1" in sys.argv else Image.fromarray(a),r))
W=2*L0; o=Image.new("RGB",(W,sum(a.height for a,_ in L))); y=0
for a,b in L: o.paste(a,(0,y)); o.paste(b,(L0,y)); y+=a.height
o.save("ref/q4.jpg",quality=90); print(o.size)
