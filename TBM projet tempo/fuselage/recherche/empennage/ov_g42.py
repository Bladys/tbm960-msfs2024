# overlay of the reconstructed fairing edge (from D-FBNV + RIAT) on brochure photo p.42
import numpy as np, sys
exec(open("kar_tri3.py",encoding="utf8").read().split('g=(G,')[0])
from PIL import Image, ImageDraw
im=Image.open("g960/p42_0.png").convert("RGB"); x0,y0,w,h=780,670,160,100; s=12
c=im.crop((x0,y0,x0+w,y0+h)).resize((w*s,h*s),Image.LANCZOS); d=ImageDraw.Draw(c)
E=[(5.78,.662,1.335),(6.217,.664,1.304),(6.269,.666,1.296),(6.368,.664,1.288),(6.419,.663,1.282),(6.521,.660,1.269),(6.567,.655,1.263),(6.617,.648,1.255),(6.663,.637,1.251),(6.707,.625,1.247),(6.757,.613,1.239),(6.807,.607,1.228),(6.855,.598,1.217),(6.900,.584,1.208),(6.954,.560,1.193),(7.015,.515,1.17)]
C=[(6.835,.537,1.158),(6.774,.569,1.139),(6.71,.58,1.131),(6.594,.635,1.097),(6.567,.619,1.098),(6.468,.63,1.085),(6.348,.659,1.061),(6.228,.661,1.045)]
def P(a,y,z): q=G.proj(G.cam,(a,-y,z))[0]; return ((q[0]-x0)*s,(q[1]-y0)*s)
for L,col in ((E,(255,40,40)),(C,(40,220,255))):
    pts=[P(*e) for e in L]
    for p in pts: d.ellipse((p[0]-3,p[1]-3,p[0]+3,p[1]+3),outline=col)
for i in range(0,w,10): d.text((i*s+2,2),str(x0+i),fill=(255,255,0)); d.line((i*s,0,i*s,6),fill=(255,255,0))
for j in range(0,h,10): d.text((2,j*s+2),str(y0+j),fill=(255,255,0)); d.line((0,j*s,6,j*s),fill=(255,255,0))
c.save("v/ov_g42.png"); print(c.size)
c2=im.crop((x0,y0,x0+w,y0+h)).resize((w*s,h*s),Image.LANCZOS); c2.save("v/ov_g42_raw.png")
