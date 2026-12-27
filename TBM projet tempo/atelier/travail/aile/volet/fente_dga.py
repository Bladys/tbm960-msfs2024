# -*- coding: utf-8 -*-
import sys; sys.dont_write_bytecode=True
sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/volet")
from pose_dga import *
im=Image.open(SRC).convert("RGB"); L=[]
for x in (37.,50.,74.,90.,113.,130.,148.2,172.3):
    p=proj(c,G.peau(x,float(G.LEVRE(x)),"h"))[0]; print("x",x,"levre px",p.round(1))
    b=(int(p[0]-45),int(p[1]-15),int(p[0]+45),int(p[1]+30)); q=im.crop(b).resize((720,360),Image.LANCZOS); d=ImageDraw.Draw(q); d.text((6,6),"x %.0f  px %d %d"%(x,*p),fill=(255,0,0)); d.line([(360,0),(360,30)],fill=(255,0,0)); L.append(q)
F=Image.new("RGB",(1440,1440)); 
for i,q in enumerate(L): F.paste(q,((i%2)*720,(i//2)*360))
F.save(O+"ref/fente_dga.jpg",quality=92)
for u,v in ((1669.7,1200.7),(1694.6,1211.4),(1699.5,1218)):
    best=None
    for t in np.arange(0,160,4.):
        P,q=section_plan(G.RAIL_I,t,81,10); uv=px(P[6:80]); dd=np.hypot(uv[:,0]-u,uv[:,1]-v); k=int(dd.argmin())
        if best is None or dd[k]<best[0]: best=(dd[k],t,q[6+k,0],q[6+k,1],P[6+k,0])
    print("point blanc",(u,v),"-> d %.1f px t %.0f s %.0f h %.0f x %.1f"%best)
