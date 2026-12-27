import warnings,sys; warnings.filterwarnings("ignore")
import fitz
from PIL import Image, ImageDraw, ImageFont
b=r"C:\Users\Rays\AppData\Local\Temp\claude\s\422729026642\scratchpad\fuselage\recherche"
d=fitz.open(b+r"\empennage\pim980.pdf")
# page, clip, fwd edge x, top y, pt per m, out
p,x0,y0,x1,y1,xf,yt,s,out,z=int(sys.argv[1]),*[float(v) for v in sys.argv[2:9]],sys.argv[9],float(sys.argv[10])
m=d[p-1].get_pixmap(matrix=fitz.Matrix(z,z),clip=fitz.Rect(x0,y0,x1,y1)); im=Image.frombytes('RGB',(m.width,m.height),m.samples); g=ImageDraw.Draw(im)
f=ImageFont.truetype("arial.ttf",16)
import math
a=math.floor((xf-x1)/s/0.05)*0.05
v=a
while v<=(xf-x0)/s+1e-6:
    X=(xf-v*s-x0)*z; big=abs(round(v/0.1)*0.1-v)<1e-6
    g.line([(X,0),(X,im.height)],fill=(255,170,170) if big else (255,225,225),width=1)
    if big: g.text((X+2,2),f"{v:.1f}",fill=(200,0,0),font=f)
    v+=0.05
v=math.floor((y0-yt)/s/0.05)*0.05
while v<=(y1-yt)/s+1e-6:
    Y=(yt+v*s-y0)*z; big=abs(round(v/0.1)*0.1-v)<1e-6
    g.line([(0,Y),(im.width,Y)],fill=(170,170,255) if big else (225,225,255),width=1)
    if big: g.text((2,Y+1),f"{v:.1f}",fill=(0,0,200),font=f)
    v+=0.05
# drawing again on top (multiply)
from PIL import ImageChops
base=Image.frombytes('RGB',(m.width,m.height),m.samples); im=ImageChops.multiply(im,base); im.save(b+"\\portes\\"+out); print(out,im.size)
