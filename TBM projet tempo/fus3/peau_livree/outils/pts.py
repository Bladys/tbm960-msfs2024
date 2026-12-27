# planche de recadrages : un point du repere projete sur plusieurs photos calees, agrandi
import sys, os, numpy as np
W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/"
os.chdir(W+"fuselage/pointage"); sys.path[:0]=[W+"fuselage/pointage"]
from calque import proj, CAM
from PIL import Image, ImageDraw
def planche(L, sortie, demi=40, zoom=8, gamma=1.0, croix=True, cols=4):
    """L : [(photo, point, etiquette)]"""
    T=[]
    for ph,p,et in L:
        u,v=proj(ph,p)[0]; im=Image.open("photos/%s.jpg"%ph).convert("RGB"); d=demi if np.isscalar(demi) else demi[ph]; x0,y0=int(u-d),int(v-d); c=im.crop((x0,y0,x0+2*d,y0+2*d)); z=2*demi*zoom if np.isscalar(demi) else 640; c=c.resize((z,z),Image.LANCZOS)
        if gamma!=1: c=c.point([int(255*(i/255)**(1/gamma)) for i in range(256)]*3)
        g=ImageDraw.Draw(c); k=z/(2*d); a,b=(u-x0)*k,(v-y0)*k
        if croix: g.line((a-14,b,a-5,b),fill=(255,0,255)); g.line((a+5,b,a+14,b),fill=(255,0,255)); g.line((a,b-14,a,b-5),fill=(255,0,255)); g.line((a,b+5,a,b+14),fill=(255,0,255))
        g.text((4,4),"%s %s (%.0f,%.0f)"%(ph,et,u,v),fill=(255,255,0)); T.append(c)
    n=len(T); r=(n+cols-1)//cols; z=T[0].width; o=Image.new("RGB",(cols*(z+4),r*(z+4)))
    for i,t in enumerate(T): o.paste(t,((i%cols)*(z+4),(i//cols)*(z+4)))
    o.save(sortie,quality=92); print(sortie,o.size)
if __name__=="__main__":
    exec(open(sys.argv[1],encoding="utf-8").read())
