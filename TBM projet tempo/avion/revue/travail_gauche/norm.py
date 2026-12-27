import sys
from PIL import Image
import numpy as np
P="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/revue/projet/texture/"; T="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/revue/travail_gauche/"
b=(875,1700,1180,1850)
o=[]
for k in ("NORM","COMP"):
    im=np.asarray(Image.open(P+"TBM960_FUSELAGE_AR_%s.png"%k).convert("RGB").crop(b)).astype(float)
    if k=="NORM": e=np.clip(127+(im-np.array([128,128,255]))*6,0,255)
    else: e=im
    o.append(Image.fromarray(e.astype(np.uint8)).resize((1500,int(1500*150/305)),Image.NEAREST))
    print(k, im.reshape(-1,3).min(0), im.reshape(-1,3).max(0), im.reshape(-1,3).mean(0))
W=Image.new("RGB",(1500,sum(i.size[1] for i in o)+10)); y=0
for i in o: W.paste(i,(0,y)); y+=i.size[1]+10
W.save(T+"x_norm.png")
