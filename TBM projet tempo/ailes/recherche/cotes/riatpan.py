import sys; sys.path.insert(0,"H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/cotes")
import numpy as np
from PIL import Image, ImageDraw, ImageFont
P="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/recherche/empennage/photos/riat19_orig.jpg"
OUT="H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/cotes/"
im=Image.open(P).convert('RGB')
C=dict(a=(2145,1722),b=(2058,1812),c=(2245,1887),d=(2140,1974),e=(2321,2046),f=(2295,1717),g=(1965,1645),h=(2216,2127),i=(2400,2192),j=(2275,2258),k=(2333,2375),l=(2500,2370),m=(2380,2478),n=(2427,2574),o=(2474,2671),p=(2125,1650))
def vign(items,out,r=52,s=6,cols=4):
    n=len(items); lig=(n+cols-1)//cols; T=int(2*r*s); S=Image.new('RGB',(cols*T,lig*T))
    for q,(k,(u,v)) in enumerate(items):
        a=np.asarray(im.crop((u-r,v-r,u+r,v+r)).resize((T,T),Image.BICUBIC),float); lo,hi=np.percentile(a,2),np.percentile(a,98); a=np.clip((a-lo)/(hi-lo),0,1)*255; c=Image.fromarray(a.astype('uint8')); d=ImageDraw.Draw(c)
        for x in range(((u-r)//10+1)*10,u+r,10): X=(x-u+r+.5)*s; d.line([(X,0),(X,T)],fill=(0,170,170) if x%50 else (255,0,255)); d.text((X+1,1),str(x),fill=(255,255,0))
        for y in range(((v-r)//10+1)*10,v+r,10): Y=(y-v+r+.5)*s; d.line([(0,Y),(T,Y)],fill=(0,170,170) if y%50 else (255,0,255)); d.text((1,Y+1),str(y),fill=(255,255,0))
        d.text((T-20,T-20),k,fill=(255,80,80)); d.rectangle([0,0,T-1,T-1],outline=(255,255,255)); S.paste(c,((q%cols)*T,(q//cols)*T))
    S.save(OUT+out,quality=90); print(out,S.size)
if __name__=='__main__':
    I=list(C.items()); vign(I[:8],'v_riat_pan1.jpg',r=50,s=4.6); vign(I[8:],'v_riat_pan2.jpg',r=50,s=4.6)
