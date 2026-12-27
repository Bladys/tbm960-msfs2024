# k129.py : traits du capot du modele poses sur n'importe quelle photo calibree, recales par un decalage local (dx,dy) : k129.py vue,cote,braquage,x0,y0,x1,y1[,dx,dy[,sans]] ... -> ref/q5.jpg
import sys, json, numpy as np
import k39
from k127 import COUL, lignes
from k126c import cam2, PH
from sansblender import E
from cam45 import tourne
from PIL import Image, ImageDraw
def lire(n):
    if n in k39.SRC: return k39.cam(n)[0], Image.open("../../recherche/empennage/photos/"+k39.SRC[n]).convert("RGB")
    return cam2(n), Image.open("../../recherche/empennage/photos/"+PH[n]).convert("RGB")
if __name__=="__main__":
    O=[]
    for q in sys.argv[1:]:
        q=q.split(","); n=q[0]; c,de,x0,y0,x1,y1=map(float,q[1:7]); dx,dy=(float(q[7]),float(q[8])) if len(q)>8 else (0,0); P,I=lire(n); W=1400; s=W/(x1-x0); H=int((y1-y0)*s); a=np.asarray(I.transform((W,H),Image.EXTENT,(x0,y0,x1,y1),Image.BICUBIC)).astype(float); lo=np.percentile(a,1); hi=np.percentile(a,99); im=Image.fromarray((255*np.clip((a-lo)/(hi-lo),0,1)**.8).astype(np.uint8)); O.append(im.copy()) if len(q)>9 else None; d=ImageDraw.Draw(im)
        for nom,x,aa,dd in lignes():
            x,aa,dd=np.broadcast_arrays(x,aa,dd); Q=np.stack([c*x,np.array([float(E.y_plan(u,v,-1)) for u,v in zip(x,aa)])-dd,aa],1); u=P(tourne(Q,de))+[dx,dy]; d.line([((p-x0)*s,(r-y0)*s) for p,r in u],fill=COUL[nom],width=2)
        p=5 if x1-x0<160 else 10
        for t in range(int(x0//p+1)*p,int(x1)+1,p): d.line([((t-x0)*s,0),((t-x0)*s,8)],fill=(255,0,0),width=2); d.text(((t-x0)*s+3,2),str(t),fill=(255,0,0))
        for t in range(int(y0//p+1)*p,int(y1)+1,p): d.line([(0,(t-y0)*s),(8,(t-y0)*s)],fill=(0,220,0),width=2); d.text((10,(t-y0)*s-5),str(t),fill=(0,220,0))
        d.text((60,20),"%s %.1f"%(n,de),fill=(255,0,255)); O.append(im)
    o=Image.new("RGB",(1400,sum(i.height+6 for i in O))); y=0
    for i in O: o.paste(i,(0,y)); y+=i.height+6
    o.save("ref/q5.jpg",quality=92); print(o.size)
