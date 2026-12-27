exec(open("sec.py").read().split("def dessine")[0])
tOV=OV[OT]; ct=cKDTree(tOV.mean(1))
exec("def pt_tri"+open("sec.py").read().split("def pt_tri")[1].split("cen=tOV")[0])
X=np.arange(-130,161,2.0); prof=[]; W=[]; Z=[]
for x in X:
    l=lc+x; P,tg,w,z=cadre(l)
    best=0; wmax=0
    for a,b,i in coupe(Gm["v"],Gm["tv"],l):
        for u in np.linspace(0,1,4):
            p2=np.array(a)*(1-u)+np.array(b)*u
            if not (-3<p2[0]<50 and 2<p2[1]<56): continue
            p3=P+w*p2[0]/MM+z*p2[1]/MM
            if i in set(ic.tolist()): continue
            d=pt_tri(p3,tOV[ct.query(p3,60)[1]]).min()*MM
            best=max(best,d)
            if 8<p2[1]<45: wmax=max(wmax,p2[0])
    prof.append(best); W.append(wmax)
prof=np.array(prof); W=np.array(W)
for f in (.05,.25,.5,.75,.9):
    ss=X[prof>f*prof.max()]; print("au-dessus de %d %% : %+d a %+d = %d mm"%(f*100,ss.min(),ss.max(),ss.max()-ss.min()))
print("maxi %.1f"%prof.max())
print(" ".join("%+d:%.1f"%(x,p) for x,p in zip(X,prof) if x%6==0 or (40<x<120 and x%2==0) or (-100<x<-60 and x%2==0)))
from PIL import Image, ImageDraw
im=Image.new("RGB",(1200,420),"white"); d=ImageDraw.Draw(im); pr=lambda x,v:(40+(x+130)*3.9, 380-v*18)
d.line([pr(x,v) for x,v in zip(X,prof)],fill="black",width=2)
for x in range(-120,161,20): d.line([pr(x,0),pr(x,-.3)],fill="black"); d.text(pr(x-5,-.5),str(x),fill="black")
for v in range(0,19,3): d.line([pr(-130,v),pr(160,v)],fill=(220,220,220)); d.text((10,pr(0,v)[1]-6),str(v),fill="black")
d.line([pr(-50,-1.3),pr(50,-1.3)],fill="red",width=4); d.text((380,405),"etendue du creux (rouge) ; bas <- x mm -> haut",fill="black")
im.save("profil.png"); np.save("prof.npy",np.stack([X,prof]))
