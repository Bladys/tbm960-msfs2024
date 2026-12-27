import sys
from PIL import Image, ImageFilter, ImageDraw, ImageFont
import numpy as np
# lc.py in out x0 y0 x1 y1 scale step gain blur
inp,out=sys.argv[1:3]; x0,y0,x1,y1=map(int,sys.argv[3:7]); sc=float(sys.argv[7]); step=int(sys.argv[8]); g=float(sys.argv[9]); b=float(sys.argv[10])
im=Image.open(inp).convert("L").crop((x0,y0,x1,y1))
a=np.asarray(im).astype(float); bl=np.asarray(im.filter(ImageFilter.GaussianBlur(b))).astype(float)
d=np.clip(128+(a-bl)*g,0,255).astype("uint8")
ci=Image.fromarray(d).resize((int((x1-x0)*sc),int((y1-y0)*sc)),Image.LANCZOS).convert("RGB")
dr=ImageDraw.Draw(ci); f=ImageFont.load_default()
for x in range((x0//step+1)*step,x1,step):
    X=(x-x0)*sc; dr.line([(X,0),(X,ci.size[1])],fill=(0,200,200)); dr.text((X+2,1),str(x),fill=(255,0,0),font=f)
for y in range((y0//step+1)*step,y1,step):
    Y=(y-y0)*sc; dr.line([(0,Y),(ci.size[0],Y)],fill=(0,200,200)); dr.text((1,Y+1),str(y),fill=(255,0,0),font=f)
ci.save(out); print(out,ci.size)
