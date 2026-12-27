import sys; sys.dont_write_bytecode=True
import numpy as np, sur
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import gaussian_filter
FO=ImageFont.truetype("C:/Windows/Fonts/arial.ttf",15)
def vue(k,cadre,z,pas,gam,f,sig):
    pr,c0,ph=sur.camera(k); x0,y0,x1,y1=cadre; c=np.clip(ph[y0:y1,x0:x1]/255,0,1); L=c.mean(2); b=gaussian_filter(L,sig); g=np.clip(.5+(L-b)*f,0,1); W=((x1-x0)*z,(y1-y0)*z)
    a=Image.fromarray(((c**gam)*255).astype(np.uint8)).resize(W,Image.BICUBIC); d=Image.fromarray((g*255).astype(np.uint8)).convert("RGB").resize(W,Image.BICUBIC); T=Image.new("RGB",(W[0]*2+8,W[1])); T.paste(a,(0,0)); T.paste(d,(W[0]+8,0)); D=ImageDraw.Draw(T)
    for X0 in (0,W[0]+8):
        for x in range((x0//pas+1)*pas,x1,pas): X=X0+(x-x0)*z; D.line([(X,0),(X,8)],fill=(255,255,0)); D.text((X+2,8),str(x),font=FO,fill=(255,60,60))
        for y in range((y0//pas+1)*pas,y1,pas): Y=(y-y0)*z; D.line([(X0,Y),(X0+8,Y)],fill=(255,255,0)); D.text((X0+10,Y-8),str(y),font=FO,fill=(255,60,60))
    T.save("rendus/st_%s.png"%k); print(k,T.size); q=np.array([pr(sur.monde("statique",np.array([[0,0,0],[1,0,0],[0,1,0],[0,0,1.]])))[i] for i in range(4)]); print("   origine",q[0].round(1),"X",(q[1]-q[0]).round(2),"Y",(q[2]-q[0]).round(2),"Z",(q[3]-q[0]).round(2))
vue("D",(3165,2285,3300,2372),10,10,.45,5,14); vue("05c",(708,296,800,384),14,10,.8,3.5,10)
