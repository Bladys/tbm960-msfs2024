# trace, dans le plan (a,y) de la paroi : bord visible du cuir (d=1.5mm), joint de porte, rive P1, arete ; et projection depuis l'oeil oppose
import sys,numpy as np; from PIL import Image,ImageDraw
sys.path.insert(0,"."); f=sys.argv[1]; out=sys.argv[2]; bt=sys.argv[3] if len(sys.argv)>3 else "bout.npz"; sys.argv=["x"]; import forme as Fo
m=np.load(f); V,F,no=m["G_V"],m["G_F"],m["G_noir"]; E={}
for t in F[~no]:
    for k in range(3): a,b=sorted((t[k],t[(k+1)%3])); E[(a,b)]=E.get((a,b),0)+1
En={tuple(sorted((t[k],t[(k+1)%3]))) for t in F[no] for k in range(3)}
B=np.array([e for e,n in E.items() if n==1 and e in En]); S=70; X=lambda P:tuple(((np.asarray(P)[...,[0,1]]-[-120.5,11])*[S,-S]+[0,9*S]).ravel())
im=Image.new("RGB",(int(8.5*S),9*S),"white"); d=ImageDraw.Draw(im)
for g in range(-120,-111): d.line([X((g,11)),X((g,20))],fill=(225,)*3); d.text(X((g,11.3)),str(g),fill=(120,)*3)
for g in range(11,20): d.line([X((-120.5,g)),X((-112,g))],fill=(225,)*3); d.text(X((-120.4,g)),str(g),fill=(120,)*3)
y=np.linspace(11,19.5,80); d.line([q for p in zip(Fo.bord_porte(y),y) for q in X(p)],fill=(220,0,0),width=2)
for e in B: d.line([q for i in e for q in X((V[i,2],V[i,1]))],fill=(0,130,0),width=3)
b=np.load(bt)["X"]; d.line([q for p in b[:,-1] for q in X((p[2],p[1]))],fill=(0,0,255),width=1)
im.save(out); print(len(B))
