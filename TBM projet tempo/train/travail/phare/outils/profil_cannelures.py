# profil horizontal moyen des cannelures (bas des optiques) et phase par rapport au centre de l'optique
from repere import *
from PIL import ImageDraw
PAS_X,PAS_Y,CX,CY=.9396,.8175,-.005,.023; OPT=[(CX+PAS_X*i,CY+PAS_Y*j) for i,j in ((-1,1),(0,1),(1,1),(-1.5,0),(1.5,0),(-1,-1),(0,-1),(1,-1))]
ppp=800; w=.47; P=[]
for k,(x,y) in enumerate(OPT):
    for (a,b) in ((-.32,-.25),(-.25,-.18)):
        im=plan(x-w,y+a,x+w,y+b,ppp).mean(2); l=im.mean(0); u=(np.arange(len(l))+.5)/ppp-w; t=l-np.convolve(np.pad(l,64,mode="edge"),np.ones(129)/129,"valid")[:len(l)]; m=np.abs(u)<.36
        best=None
        for pas in np.arange(.076,.0861,.0002):
            c=(t[m]*np.exp(-2j*np.pi*u[m]/pas)).sum(); c2=(t[m]*np.exp(-4j*np.pi*u[m]/pas)).sum(); s=abs(c)+abs(c2)
            if best is None or s>best[0]: best=(s,pas,np.degrees(np.angle(c)),np.degrees(np.angle(c2)))
        P.append(t/t[m].std()); X=[round(float(u[i]),3) for i in range(1,len(t)-1) if t[i]>t[i-1] and t[i]>=t[i+1] and t[i]>.3*t[m].std() and abs(u[i])<.42]
        print(k,(a,b),"pas %.4f phase1 %.0f phase2 %.0f"%best[1:],"clairs",X)
M=np.mean(P,0); im=Image.new("RGB",(1504,500),(255,255,255)); d=ImageDraw.Draw(im); f=lambda i,v:(i*2,250-v*70); d.line([f(i,v) for i,v in enumerate(M)],fill=(0,0,0),width=2)
for i in range(-6,7): q=(i*.080+w)*ppp; d.line((*f(q,3),*f(q,-3)),fill=(255,0,0) if i else (0,0,255))
im.save(S+"vues/profil_can.png" if "S" in globals() else TR+"/travail/phare/vues/profil_can.png")
for k in (4,7,6):
    x,y=OPT[k]; Image.fromarray(plan(x-.47,y-.47,x+.47,y+.05,1700).astype(np.uint8)).save(TR+"/travail/phare/vues/can_%d.jpg"%k,quality=93)
