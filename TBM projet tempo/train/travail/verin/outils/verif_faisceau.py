# projection des points reconstruits dans les huit vues, planche de controle
import sys, json, math
sys.dont_write_bytecode=True; W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"; sys.path.insert(0,W+"/train/travail/verin/outils"); sys.path.insert(0,W+"/train/src")
import numpy as np
from scipy.spatial.transform import Rotation as Rot
from PIL import Image, ImageDraw, ImageFont
from faisceau_att import OBS, W_, H_
J=json.load(open(W+"/train/travail/verin/faisceau_att.json")); f=J["f"]; F=ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf",15)
OO=dict(q1=(0,0),q2=(950,0),q3=(0,712),q4=(950,712))
def cam(v): p=np.array(J["poses"][v]); return Rot.from_rotvec(p[:3]).as_matrix(),p[3:6]
def pj(v,P):
    R,t=cam(v); q=np.atleast_2d(P)@R.T+t; u=f*q[:,0]/q[:,2]+W_/2; w=f*q[:,1]/q[:,2]+H_/2
    if v.startswith("lh"): u=W_-u
    return np.stack([u,w],1),q[:,2]
def vue(v):
    im=Image.open(W+"/bas/mount_%s.jpg"%v[:2]).convert("RGB"); ox,oy=OO["q"+v[2]]; return im.crop((ox,oy,ox+950,oy+712))
if __name__=="__main__":
    P={k:np.array(p) for k,p in J["points"].items()}; pl=Image.new("RGB",(1900,712*2))
    for lot in ("lh","rh"):
        pl=Image.new("RGB",(1900,1424))
        for i in range(4):
            v="%s%d"%(lot,i+1); im=vue(v); d=ImageDraw.Draw(im)
            for k,p in P.items():
                if k=="LH": continue
                (u,w),z=pj(v,p)[0][0],pj(v,p)[1][0]; vu=k in OBS[v]; c=(255,40,40) if vu else (0,220,255); d.ellipse((u-4,w-4,u+4,w+4),outline=c,width=2); d.text((u+5,w-8),k,fill=c,font=F)
            pl.paste(im,((i%2)*950,(i//2)*712)); R,t=cam(v); C=-R.T@t; print(v,"camera en",np.round(C,1),"distance %.1f"%np.linalg.norm(C-P["RC"]))
        pl.save(W+"/train/travail/verin/ref/v_%s.jpg"%lot,quality=90)
