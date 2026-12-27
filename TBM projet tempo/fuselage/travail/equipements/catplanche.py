# photo du fabricant | rendu par la camera calee | photo et bord du rendu ; ecart des silhouettes : catplanche.py sortie.jpg cle ...
import sys, glob, numpy as np
from PIL import Image, ImageOps, ImageDraw
from scipy.ndimage import distance_transform_edt, gaussian_filter, binary_fill_holes, label
R="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/recherche/antennes/"; I=lambda n:[g for g in glob.glob(R+"**/"+n,recursive=True)][0]
import json
CAS=dict(ci490=("red/ci490_32.png",(0,0,384,385),82),ga58=("ga58_p.jpg",(150,160,560,520),219),ci105=("red/cat_ci105.png",(0,0,367,361),75),elt=("elt_110_338_p.jpg",(360,110,1000,1210),62),eltpied=("elt_110_338_p.jpg",(382,857,682,1197),62)); L=[]
CAS.update({"mk_"+k:(d["f"],tuple(d["b"]),12) for k,d in json.load(open("mk_cas.json")).items()})
for k in sys.argv[2:]:
    f,b,ec=CAS[k]; ph=Image.open(f if "/" in f else I(f)); print(k,ph.size)
    if k=="ci105": im=Image.open("red/ci105_i.png").convert("RGB"); m=np.asarray(Image.open("red/ci105_m.png").convert("L")).astype(float); bg=Image.new("RGB",im.size,(255,255,255)); ph=Image.composite(im,bg,Image.fromarray(m.astype(np.uint8)))
    ph=ph.convert("RGB").crop(b); r=Image.open("vues/k_%s.png"%k); W=620; H=round(W*(b[3]-b[1])/(b[2]-b[0])); p=ph.resize((W,H),Image.BICUBIC); a=r.resize((W,H),Image.LANCZOS); al=np.asarray(a.split()[-1]).astype(float)/255; fond=Image.new("RGB",(W,H),(250,250,250)); q=Image.composite(a.convert("RGB"),fond,a.split()[-1])
    e=np.abs(np.hypot(*np.gradient(gaussian_filter(al,.8)))); ov=np.asarray(p).copy(); t=e>.16; ov[t]=(0,190,0); o=Image.new("RGB",(3*W+12,H),(30,30,30))
    for i,x in enumerate((p,q,Image.fromarray(ov))): o.paste(x,(i*(W+6),0))
    L.append(o)
S=Image.new("RGB",(max(o.width for o in L),sum(o.height+6 for o in L)),(30,30,30)); y=0
for o in L: S.paste(o,(0,y)); y+=o.height+6
S.save(sys.argv[1],quality=92); print(S.size)
