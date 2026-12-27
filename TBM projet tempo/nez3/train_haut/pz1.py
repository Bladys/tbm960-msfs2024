import sys
from PIL import Image
import numpy as np
W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"
def g(im,k=1.3,gm=.65): a=np.asarray(im).astype(float)/255; return Image.fromarray((255*np.clip(a*k,0,1)**gm).astype("uint8"))
ph=Image.open(W+"/train/photos/z1ljcq.jpg").convert("RGB"); r=Image.open(W+"/nez3/train_haut/vues/%s/r_z1ljcq.png"%sys.argv[1]).convert("RGB")
a=g(ph.crop((500,0,1000,400)).resize((1172,938),Image.LANCZOS)); o=Image.new("RGB",(2352,938),(255,0,255)); o.paste(a,(0,0)); o.paste(g(r,1.15,.8),(1180,0)); o.save(W+"/nez3/train_haut/vues/"+sys.argv[2]); print(o.size)
