import sys; sys.path.insert(0,"H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/cotes")
import numpy as np, aile_off as A
from camera import Cam
from PIL import Image, ImageDraw
P="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/pointage/photos/"; O="H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/cotes/"
def versH(b,Y,z):
    """bras, Y (droite +), z du plan -> repere projet H (x gauche +, y, a), pouces ; conversion du rapport empennage"""
    b,Y,z=map(np.asarray,(b,Y,z)); return np.stack(np.broadcast_arrays(-Y/.0254,39.8203*z-.9306*b-58.68,-39.8203*b-.9306*z+47.80),-1)
def section(y,z0,G,sg=-1,n=81,fl=0,cal=2.):
    (au,zu),(al,zl)=A.section(y,G,cal,z0,n=n); d=fl*(y/6.0805)**2; return versH(au,sg*y,zu+d),versH(al,sg*y,zl+d)
def dessin(photo,box,s,out,var,sts,sg=-1):
    C=Cam(photo); im=Image.open(P+photo+'.jpg').convert('RGB'); x0,y0,x1,y1=box; c=im.crop(box).resize((int((x1-x0)*s),int((y1-y0)*s)),Image.LANCZOS); d=ImageDraw.Draw(c)
    for (z0,G,fl,cal),col in var:
        for y in sts:
            for L in section(y,z0,G,sg,fl=fl,cal=cal): q=C.proj(L); d.line([((u-x0+.5)*s,(v-y0+.5)*s) for u,v in q],fill=col,width=1)
        for k in (0,):
            LE=[section(y,z0,G,sg,n=3,fl=fl,cal=cal)[0][0] for y in np.linspace(.76,6.08,40)]; q=C.proj(np.array(LE)); d.line([((u-x0+.5)*s,(v-y0+.5)*s) for u,v in q],fill=col,width=1)
            TE=[section(y,z0,G,sg,n=3,fl=fl,cal=cal)[0][-1] for y in np.linspace(.76,6.08,40)]; q=C.proj(np.array(TE)); d.line([((u-x0+.5)*s,(v-y0+.5)*s) for u,v in q],fill=col,width=1)
    for x in range((x0//100+1)*100,x1,100): d.text(((x-x0)*s,2),str(x),fill=(255,255,0)); d.line([((x-x0+.5)*s,0),((x-x0+.5)*s,8)],fill=(255,255,0))
    for y in range((y0//100+1)*100,y1,100): d.text((2,(y-y0)*s),str(y),fill=(255,255,0)); d.line([(0,(y-y0+.5)*s),(8,(y-y0+.5)*s)],fill=(255,255,0))
    c.save(O+out,quality=92); print(out,c.size)
if __name__=='__main__':
    C=Cam('fhahf554'); print('camera',np.round(C.pos,1),C.w,C.h)
    v1=((.933,6.62,-.005,1.9),(255,0,255)); v2=((.973,6.5,0,2.0),(0,255,0))
    dessin('fhahf554',(1150,1050,2350,1420),1.5,'v_hf554_mod1.jpg',[v1,v2],(.76,2,3,4,5,5.5,6.08))
