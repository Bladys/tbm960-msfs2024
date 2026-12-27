# tube droit sur N961PG : agrandissement avec repere, bords du modele et decoupe
from commun import *
ph="n961pg"; x0,y0,w,h=4905,1945,255,160; z=7.0; im=crop(ph,(x0,y0,w,h),int(w*z),1.5); d=ImageDraw.Draw(im); F=ImageFont.truetype("arial.ttf",22)
print(im.size,"px/in",ech(ph,(-15.5,0,-18))*z)
for u in range(0,im.width,100): d.line((u,0,u,14),fill=(255,255,0),width=2); d.text((u+3,4),str(u),fill=(255,255,0),font=F)
for v in range(0,im.height,100): d.line((0,v,14,v),fill=(255,255,0),width=2); d.text((18,v-12),str(v),fill=(255,255,0),font=F)
im.save(MOI+"/vues/droit_pg.jpg",quality=93)
