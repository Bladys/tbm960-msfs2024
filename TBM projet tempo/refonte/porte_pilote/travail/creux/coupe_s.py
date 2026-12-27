# coupe_s.py <sortie> <s...> : coupes perpendiculaires au contour (e en largeur vers l'exterieur du contour, d en hauteur), porte fermee : champ gris, garniture rouge, coque du poste noir, autres couleurs
import sys; OUT=sys.argv[1]; SS=[float(v) for v in sys.argv[2:]]
exec(open("H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte_pilote/travail/charge.py").read().replace("avion/src/fuselage","porte_pilote/travail/creux/src/fuselage"))
from PIL import Image, ImageDraw; _n=P._n
D=dict(np.load("avant.npz")); D.update(np.load("coque.npz")); noms=sorted({k.split("|")[0] for k in D})
E0,E1,Z0,Z1=-3.2,2.2,-4.2,.4; Z=130; W,H=int((E1-E0)*Z),int((Z1-Z0)*Z); pal=["#1f77b4","#2ca02c","#9467bd","#ff7f0e","#17becf","#e377c2","#8c564b","#bcbd22"]; ims=[]
for s in SS:
    q,w,_=au([s]); p0=K.point(q,0)[0]; e1=K.point(q+w*.5,0)[0]; ez=_n(e1-p0); r=REL(p0[None]); pi=K.point(q,-2.0)[0]; nz=_n(p0-pi); ez=_n(ez-(ez@nz)*nz); t=np.cross(ez,nz)
    X_,Y_=np.meshgrid(E0+(np.arange(W)+.5)/Z,Z1-(np.arange(H)+.5)/Z); Q=p0+X_.reshape(-1,1)*ez+Y_.reshape(-1,1)*nz; f=C._par_paquets(f_haut,Q).reshape(H,W); im=np.full((H,W,3),255,np.uint8); im[f<0]=(205,205,195); im=Image.fromarray(im); d=ImageDraw.Draw(im); px=lambda p:((p@ez-E0)*Z,(Z1-p@nz)*Z)
    for g in range(-4,3): d.line([((g-E0)*Z,0),((g-E0)*Z,H)],fill="#ddd"); d.line([(0,(Z1-g)*Z),(W,(Z1-g)*Z)],fill="#ddd"); d.text(((g-E0)*Z+2,H-14),str(g),fill="#888"); d.text((2,(Z1-g)*Z),str(g),fill="#888")
    leg={}
    for n in noms:
        V,T=D[n+"|V"]-p0,D[n+"|T"]
        if not len(T): continue
        h=V@t; T=T[(h[T].min(1)<0)&(h[T].max(1)>=0)]
        for tr in T:
            p=[]
            for a,b in ((0,1),(1,2),(2,0)):
                a,b=tr[a],tr[b]
                if (h[a]<0)!=(h[b]<0): p.append(V[a]+(V[b]-V[a])*h[a]/(h[a]-h[b]))
            if len(p)==2 and E0<p[0]@ez<E1 and Z0<p[0]@nz<Z1:
                if n not in leg: leg[n]="black" if n.startswith(("coque","plafond")) else "#d62728" if n=="PP_GARNITURE_HAUT" else pal[len(leg)%8]
                d.line([px(p[0]),px(p[1])],fill=leg[n],width=3 if leg[n] in ("black","#d62728") else 2)
    d.text((8,4),"s %.1f  %s"%(s,p0.round(1)),fill="black")
    for i,(n,c) in enumerate(leg.items()): d.text((8,18+12*i),n,fill=c)
    ims.append(np.array(im))
c=3; ims+=[np.full_like(ims[0],255)]*((-len(ims))%c); Image.fromarray(np.vstack([np.hstack(ims[i:i+c]) for i in range(0,len(ims),c)])).save(OUT)
