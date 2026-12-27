# usage: ortho_zoom.py ortho.jpg out y0 y1 arm0 arm1 zoom : crop of an ortho view (3 mm/px, margin 34, arm0 3.92, y0 .45) with rulers in metres
import sys
from PIL import Image,ImageDraw,ImageFont,ImageEnhance
s,o=sys.argv[1:3]; y0,y1,a0,a1,z=map(float,sys.argv[3:8]); im=Image.open(s); px=lambda y:34+(y-.45)/.003; py=lambda a:34+(a-3.92)/.003
c=im.crop((int(px(y0)),int(py(a0)),int(px(y1)),int(py(a1)))); W,H=c.size; c=c.resize((int(W*z),int(H*z)),Image.LANCZOS); c=ImageEnhance.Contrast(c).enhance(1.1); g=ImageDraw.Draw(c); f=ImageFont.truetype('arial.ttf',15)
st=.02 if (y1-y0)<.8 else .05
import math
y=math.ceil(y0/st)*st
while y<y1:
    u=(px(y)-int(px(y0)))*z; L=22 if abs(y/(5*st)-round(y/(5*st)))<.01 else 10; g.line((u,0,u,L),fill=(255,0,255),width=2); g.line((u,c.height-L,u,c.height),fill=(255,0,255),width=2)
    if L==22: g.text((u+3,6),'%.2f'%y,fill=(255,0,255),font=f)
    y+=st
a=math.ceil(a0/st)*st
while a<a1:
    v=(py(a)-int(py(a0)))*z; L=22 if abs(a/(5*st)-round(a/(5*st)))<.01 else 10; g.line((0,v,L,v),fill=(255,0,255),width=2); g.line((c.width-L,v,c.width,v),fill=(255,0,255),width=2)
    if L==22: g.text((25,v-8),'%.2f'%a,fill=(255,0,255),font=f)
    a+=st
c.save(o,quality=92); print(c.size)
