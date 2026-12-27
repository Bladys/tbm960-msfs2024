import json,sys,os,glob
import numpy as np
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
T="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/revue/travail_train/"
R=json.load(open(T+"ilots.json"))
f=R["OUIES_VENTRE"]["f"]; f=sorted(f,key=lambda q:-q[6])
print("unite aire",sum(q[6] for q in f))
for q in f[:8]:
    uv=np.array(q[7]); v=np.array(q[9]); 
    L=[np.linalg.norm(v[i]-v[(i+1)%len(v)]) for i in range(len(v))]; l=[np.linalg.norm(uv[i]-uv[(i+1)%len(v)])*4096 for i in range(len(v))]
    print([round(x,2) for x in q[:6]],"aire",q[6],"cotes",[round(x,3) for x in L],"texels/4096",[round(x,1) for x in l],"uv",[[round(a*4096,1) for a in u] for u in uv.tolist()])
