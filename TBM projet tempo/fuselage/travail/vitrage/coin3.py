"""rings du cadre de pare-brise projetes sur les photos : coin3.py sortie vue..."""
import sys; sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/travail/vitrage")
from unittest.mock import MagicMock
for m in ("bpy","bmesh","mathutils","mathutils.bvhtree","mathutils.geometry"): sys.modules.setdefault(m, MagicMock())
import json, numpy as np; from PIL import Image, ImageDraw
B="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/"; sys.path[:0]=[B+"src"]; V=B+"travail/vitrage/"
import cotes_fuselage as F; F.PARE_BRISE=[tuple(p) for p in json.load(open(V+"pare_brise_corrige2.json"))]
src=open(V+"dev/partie1.py",encoding="utf8").read()+"\n"+open(V+"dev/partie2.py",encoding="utf8").read(); ns={}; exec(compile(src,"p","exec"),ns); T=ns["T"]
cap={}
def cour(K,R,D,fins,**k): cap["R"],cap["D"]=np.asarray(R),np.asarray(D); return ("p",)
ns["couronne"]=cour; K,C,U,P,Cb,Ch,xm=ns["_pb"](); LU=T.longueur(U,False); W=T._dehors(U,False); W=W if (W[len(W)//2]@[-1,0])>0 else -W; norme=ns["repere_pb"](LU,P); ns["cadre_pb"](U,P,LU,W,norme); R,D=cap["R"],cap["D"]; K0=ns["K0"]
PH=json.load(open(V+"photos_vitrage.json",encoding="utf8"))
def proj(c,X):
    Q=np.array(c["R"]); p=(np.asarray(X,float)-np.array(c["pos"]))@Q.T; x,y=p[:,0]/p[:,2],p[:,1]/p[:,2]; r2=x*x+y*y; k=1+c.get("k1",0)*r2; return np.stack([c["f"]*x*k+c["w"]/2,c["f"]*y*k+c["h"]/2],1)
COL=[(90,90,90),(90,90,90),(90,90,90),(120,120,120),(0,160,255),(255,0,0),(255,140,0),(255,0,255),(0,255,0),(0,120,0)]
if __name__=="__main__":
    ims=[]
    for v in sys.argv[2:]:
        q=PH["vues"][v]; c=PH["cameras"][q["photo"]]; f=V+"vues/p_%s.jpg"%v; im=Image.open(f).convert("RGB"); Z=1.0*im.width/q["w"]; d=ImageDraw.Draw(im)
        for r in range(4,R.shape[1]):
            X=K0.point(R[:,r],D[:,r]) if np.ndim(D[:,r]) else K0.point(R[:,r],D[:,r]); p=(proj(c,X)-[q["x0"],q["y0"]])*Z; d.line([tuple(a) for a in np.r_[p,p[:1]]],fill=COL[r],width=2)
            if r in (5,7):
                for a in p: d.ellipse((a[0]-3,a[1]-3,a[0]+3,a[1]+3),outline=COL[r])
        ims.append(im)
    o=Image.new("RGB",(sum(i.width for i in ims[:2]),sum(max(a.height for a in ims[k:k+2]) for k in range(0,len(ims),2)))); y=0
    for k in range(0,len(ims),2):
        x=0
        for i in ims[k:k+2]: o.paste(i,(x,y)); x+=i.width
        y+=max(a.height for a in ims[k:k+2])
    o.save(V+"vues/"+sys.argv[1]); print(o.size, R.shape)
