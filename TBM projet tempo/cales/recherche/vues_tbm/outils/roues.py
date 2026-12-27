import sys,numpy as np; sys.path.insert(0,sys.path[0])
from cam import *
from PIL import Image,ImageDraw
PV="H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/photos_videos/"
F=dict(fhahf554=PV+"TBM960_F-HAHF_2023-05_EBACE_EB237554_3840.jpg",fhahf651=PV+"TBM960_F-HAHF_2023-05_EBACE_EB237651_3840.jpg")
O=sys.path[0]+"/../crops/"
t=np.linspace(0,2*np.pi,181)
def cercle(x,y,a,r): return np.c_[np.full(181,x),y+r*np.sin(t),a+r*np.cos(t)]
for ph,boxes in dict(fhahf554=[(1560,1330,1800,1545),(1640,1400,2020,1690)],fhahf651=[(1560,1360,1800,1560),(1780,1420,2140,1730)]).items():
    im0=Image.open(F[ph]).convert("RGB")
    for n,b in enumerate(boxes):
        k=5; im=im0.crop(b).resize(((b[2]-b[0])*k,(b[3]-b[1])*k),Image.LANCZOS).point([min(255,int(255*(i/255)**.6)) for i in range(256)]*3); d=ImageDraw.Draw(im)
        for s,c in ((-1,(255,0,0)),(1,(0,255,0))):
            for dx,cc in ((-2.8,c),(0,(255,255,0)),(2.8,c)):
                P=(proj(ph,cercle(s*76.26+dx,-44.13,-160.8,8.8))-[b[0],b[1]])*k; d.line([tuple(p) for p in P],fill=cc)
                P=(proj(ph,cercle(s*76.26+dx,-44.13,-160.8,8.8*0+ 4.6))-[b[0],b[1]])*k; d.line([tuple(p) for p in P],fill=cc)
        im.save(O+f"roue_{ph}_{n}.png"); print(ph,n,im.size)
    for s in (-1,1): 
        p=proj(ph,[[s*76.26,-44.13,-160.8]]); o=np.array(C[ph]["pos"]); D=np.linalg.norm(o-[s*76.26,-44.13,-160.8]); print(ph,s,"moyeu px",p.round(1),"distance",round(D,1),"po ; mm/px",round(D*25.4/C[ph]["f"],3))
