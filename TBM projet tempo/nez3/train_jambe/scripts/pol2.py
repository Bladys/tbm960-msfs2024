import sys; sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/nez3/train_jambe/scripts")
from polaire import *
P=W+"/train/vues/6prd11.jpg"
for y in (14.60,14.66,14.72): planche("6prd11",[P],y,1.5,2.6,-75,75,W+"/nez3/train_jambe/pol_%d.png"%round(y*100),nr=330,na=900)
ims=[Image.open(W+"/nez3/train_jambe/pol_%d.png"%n) for n in (1460,1466,1472)]; o=Image.new("RGB",(900,sum(i.height for i in ims))); yy=0
for i in ims: o.paste(i,(0,yy)); yy+=i.height
o.save(W+"/nez3/train_jambe/pol2.png")
