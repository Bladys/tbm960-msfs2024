# coupe_av.py <sortie> <y...> : coupes horizontales du coin avant haut : champ exact (gris), maillage de garniture (rouge), autres pieces
import sys; OUT=sys.argv[1]; YS=[float(v) for v in sys.argv[2:]]
exec(open("H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte_pilote/travail/charge.py").read().replace("avion/src/fuselage","porte_pilote/travail/creux/src/fuselage"))
from PIL import Image, ImageDraw
D=np.load("avant.npz"); noms=sorted({k.split("|")[0] for k in D.files}); X0,X1,A0,A1=19.5,25.5,-120.5,-111.5; E_=110; W,H=int((A1-A0)*E_),int((X1-X0)*E_)
col={"PP_GARNITURE_HAUT":"#d62728","PP_PEAU":"#1f77b4","PP_CAISSON":"#2ca02c","PP_HABILLAGE":"#9467bd","PP_BORD_LEVRE":"#ff7f0e"}
ims=[]
for y in YS:
    Aa,Xx=np.meshgrid(A0+(np.arange(W)+.5)/E_,X0+(np.arange(H)+.5)/E_); Q=np.stack([Xx.ravel(),np.full(W*H,y),Aa.ravel()],1); f=C._par_paquets(f_haut,Q).reshape(H,W); r=REL(Q); im=np.full((H,W,3),255,np.uint8); im[f<0]=(205,205,195); im=Image.fromarray(im); d=ImageDraw.Draw(im); px=lambda p:((p[2]-A0)*E_,(p[0]-X0)*E_)
    for g in range(int(A0),int(A1)+1): d.line([(( g-A0)*E_,0),((g-A0)*E_,H)],fill="#ddd"); d.text(((g-A0)*E_+2,H-14),str(g),fill="#888")
    for g in range(20,26): d.line([(0,(g-X0)*E_),(W,(g-X0)*E_)],fill="#ddd"); d.text((2,(g-X0)*E_),str(g),fill="#888")
    leg=set()
    for n in noms:
        if n+"|T" not in D.files: continue
        V,T=D[n+"|V"],D[n+"|T"]; h=V[:,1]-y
        if len(T)==0: continue
        s=T[(h[T].min(1)<0)&(h[T].max(1)>=0)]
        for tr in s:
            p=[]
            for a,b in ((0,1),(1,2),(2,0)):
                a,b=tr[a],tr[b]
                if (h[a]<0)!=(h[b]<0): p.append(V[a]+(V[b]-V[a])*h[a]/(h[a]-h[b]))
            if len(p)==2 and A0<p[0][2]<A1 and X0<p[0][0]<X1: d.line([px(p[0]),px(p[1])],fill=col.get(n,"#777"),width=3 if n in col else 1); leg.add(n)
    d.text((8,8),"y %.1f  "%y+" ".join(sorted(leg)),fill="black"); ims.append(np.array(im))
n=len(ims); c=2 if n>1 else 1; ims+= [np.full_like(ims[0],255)]*((-n)%c); Image.fromarray(np.vstack([np.hstack(ims[i:i+c]) for i in range(0,len(ims),c)])).save(OUT)
for s in ("HAUTE",): pass
