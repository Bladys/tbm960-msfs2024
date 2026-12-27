# k47.py : profils le long de a des ouïes redressées (photo et rendu), et agrandissement
import numpy as np, sys
sys.argv=["k46.py","1.1"]; exec(open("k46.py").read().split("o=Image.new")[0])
from scipy.ndimage import zoom
L=[]
for (x0,x1,a0,a1) in ((5.2,0.2,-328,-333.2),(5.2,.2,-321.3,-326.5),(-.4,-5.4,-327.6,-332.8)):
    i0,i1=int((6.5-x0)*s),int((6.5-x1)*s); j0,j1=int((-312-a0)*s),int((-312-a1)*s)
    for m,g in ((a,.5),(b,.5)):
        c_=m[j0:j1,i0:i1]; im=Image.fromarray((255*(c_/255)**g).clip(0,255).astype(np.uint8)).resize((int((x0-x1)*180),int((a0-a1)*180)),Image.BICUBIC); d=ImageDraw.Draw(im)
        for t in np.arange(np.ceil(a1*2)/2,a0,.5): d.line([(0,(a0-t)*180),(10 if t%1 else 22,(a0-t)*180)],fill=(0,255,0),width=2); (t%1==0) and d.text((25,(a0-t)*180-6),"%d"%t,fill=(0,255,0))
        for t in range(int(np.ceil(x1)),int(x0)+1): d.line([((x0-t)*180,0),((x0-t)*180,14)],fill=(255,0,0),width=2); d.text(((x0-t)*180+3,10),str(t),fill=(255,0,0))
        L.append(im)
W=L[0].width; H=L[0].height; o=Image.new("RGB",(2*W+8,3*H+16))
for k,im in enumerate(L): o.paste(im,((k%2)*(W+8),(k//2)*(H+8)))
o.save("ref/q4.jpg",quality=90); print(o.size)
for nom,(x0,x1),a0 in (("gauche bas",(3.3,2.3),-328),("gauche milieu",(3.3,2.3),-321.3),("gauche haut",(3.0,2.0),-314.8),("droite bas",(-2.6,-3.6),-327.6)):
    i0,i1=int((6.5-x0)*s),int((6.5-x1)*s)
    for t,m in (("photo",a),("rendu",b)):
        v=m[:,i0:i1].mean((1,2)); L_=[]
        for z in np.arange(a0,a0-5.6,-.2): L_.append("%d"%v[int((-312-z)*s)])
        print(nom,t," ".join(L_))
