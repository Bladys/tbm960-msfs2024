# k124.py : le capot de bielles sur les cinq photos : crée les vues hood_* (cadre autour du capot), puis planche photo | rendu -> ref/q5.jpg ; « k124.py vues » écrit cams.json, « k124.py » compose
import sys, json, numpy as np
from k39 import SRC, cam
from sansblender import E
from cam45 import tourne
V={"nx":(1,-11.),"ri":(1,-5.),"ds":(-1,-2.6),"p2":(1,-10.),"bl":(1,-9.3)}; ET={"nx":"direction:0,profondeur:-11","ri":"direction:0,profondeur:-5","ds":"direction:.4,profondeur:-2.6","p2":"direction:2.78,profondeur:-10","bl":"direction:-16.5,profondeur:-9.3"}
def cadre(n):
    c,de=V[n]; P=cam(n)[0]; X=[(x,a,d) for x in (39.3,45.3) for a in (-384.6,-393.2) for d in (0,1.6)]; Q=np.array([[c*x,float(E.y_plan(x,a,-1))-d,a] for x,a,d in X]); u=P(tourne(Q,de)); lo,hi=u.min(0)-4,u.max(0)+4; w=max(hi[0]-lo[0],(hi[1]-lo[1])/.7); m=(lo+hi)/2; return m[0]-w/2,m[1]-.35*w,w,.7*w
if __name__=="__main__":
    if len(sys.argv)>1:
        J=json.load(open("cams.json"))
        for n in V: x,y,w,h=cadre(n); J["vues"]["hood_"+n]=dict(photo=n,x0=round(x),y0=round(y),w=int(round(w)),h=int(round(h)),centre=[42.3*V[n][0],24,-389],large=9,etat=ET[n])
        json.dump(J,open("cams.json","w"),indent=1); print({n:J["vues"]["hood_"+n] for n in V})
    else:
        from PIL import Image, ImageDraw
        J=json.load(open("cams.json"))["vues"]; L=[]
        for n in V:
            q=J["hood_"+n]; I=Image.open("../../recherche/empennage/photos/"+SRC[n]).convert("RGB"); W=930; H=int(W*q["h"]/q["w"]); a=I.transform((W,H),Image.EXTENT,(q["x0"],q["y0"],q["x0"]+q["w"],q["y0"]+q["h"]),Image.BICUBIC); A=np.asarray(a).astype(float); lo,hi=np.percentile(A,[.5,99.5]); a=Image.fromarray((255*np.clip((A-lo)/(hi-lo),0,1)**.8).astype(np.uint8)); r=Image.open("vues/r_hood_%s.png"%n).convert("RGB").resize((W,H),Image.LANCZOS); o=Image.new("RGB",(W*2+6,H+6)); o.paste(a,(0,0)); o.paste(r,(W+6,0)); d=ImageDraw.Draw(o); s=W/q["w"]
            p=5 if q["w"]<80 else 10
            for u in range(int(q["x0"]//p+1)*p,int(q["x0"]+q["w"])+1,p):
                for z in (0,W+6): d.line([((u-q["x0"])*s+z,0),((u-q["x0"])*s+z,8)],fill=(255,0,0),width=2); d.text(((u-q["x0"])*s+z+3,2),str(u),fill=(255,0,0))
            for u in range(int(q["y0"]//p+1)*p,int(q["y0"]+q["h"])+1,p):
                for z in (0,W+6): d.line([(z,(u-q["y0"])*s),(z+8,(u-q["y0"])*s)],fill=(0,200,0),width=2); d.text((z+10,(u-q["y0"])*s-5),str(u),fill=(0,200,0))
            d.text((60,20),n,fill=(255,0,255)); L.append(o)
        N=sys.argv; h=sum(i.height for i in L); o=Image.new("RGB",(L[0].width,h)); y=0
        for i in L: o.paste(i,(0,y)); y+=i.height
        o.save("ref/q5.jpg",quality=90); print(o.size)
