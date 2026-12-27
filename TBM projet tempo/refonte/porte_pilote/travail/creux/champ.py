# coupes et vue de la surface exacte, sans Blender.  champ.py <prefixe>
import sys; PF=sys.argv[1]
exec(open("H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte_pilote/travail/charge.py").read().replace("avion/src/fuselage","porte_pilote/travail/creux/src/fuselage"))
_n,_n2=P._n,P._n2; from PIL import Image, ImageDraw
src=open("coupe_pm.py",encoding="utf8").read(); i=src.index("def pt_paroi"); j=src.index("if __name__"); exec(src[i:j])
o,R,sg=P.rep_poche(); print("repere poche",o.round(3),R.T.round(3).tolist()); D=np.load("apres.npz")
t=np.array([.144,-.549,.823]); u=np.array([.962,-.117,-.246]); n=np.array([-.232,-.827,-.511]); O0=np.array([21.28,20.36,-128.127])
try: A3,G3=P.anneaux_poche()
except Exception as e: print("poche",repr(e)); A3=None
ims=[]
for q0 in (-.6,.2,2,3.6,4.3):
    c=O0+t*(q0-1.95)/.985; E_=110; W,H=int(5*E_),int(4.4*E_); X_,Y_=np.meshgrid((np.arange(W)+.5)/E_-2.5,1.7-(np.arange(H)+.5)/E_); Q=c+X_.reshape(-1,1)*u+Y_.reshape(-1,1)*n; f=C._par_paquets(f_haut,Q).reshape(H,W); im=np.full((H,W,3),255,np.uint8); im[f<0]=(200,200,190); im=Image.fromarray(im); d=ImageDraw.Draw(im); px=lambda p:((p[0]+2.5)*E_,(1.7-p[1])*E_)
    for g in np.arange(-3,3,.5): d.line([px((g,-3)),px((g,2))],fill="#ccc" if g else "#888"); d.line([px((-2.5,g)),px((3,g))],fill="#ccc" if g else "#888")
    for k in ("VITRE_PILOTE","VITRE_PILOTE_CADRE_INT","PP_JOINT_GLACE","PP_PEAU"):
        V,T=D[k+"|V"],D[k+"|T"]; h=(V-c)@t
        for tr in T[(h[T].min(1)<0)&(h[T].max(1)>=0)]:
            p=[]
            for a,b in ((0,1),(1,2),(2,0)):
                a,b=tr[a],tr[b]
                if (h[a]<0)!=(h[b]<0): x=V[a]+(V[b]-V[a])*h[a]/(h[a]-h[b])-c; p.append(px((x@u,x@n)))
            if len(p)==2: d.line(p,fill="#d62728" if "PEAU" in k else "#1f77b4" if k=="VITRE_PILOTE" else "#2ca02c",width=2)
    if A3 is not None:
        P3=o+A3.reshape(-1,3)@R.T; P3=P3.reshape(A3.shape); h=(P3-c)@t; m=len(P3)
        for a in range(m):
            b=(a+1)%m
            if (h[a,0]<0)!=(h[b,0]<0): w=h[a]/(h[a]-h[b]); L=P3[a]*(1-w)[:,None]+P3[b]*w[:,None]-c; d.line([px((x@u,x@n)) for x in L],fill="black",width=3)
    d.text((5,5),"q %.1f"%q0,fill="black"); ims.append(np.array(im))
Image.fromarray(np.hstack(ims)).save(PF+"_coupes.png")
c=np.load("cam_sil.npz"); k=.45; W,H=int(1171*k),int(1100*k); U,V=np.meshgrid((np.arange(W)+.5)/k,(np.arange(H)+.5)/k+800); Dd=np.stack([(U-c["cx"])/c["f"],(V-c["cy"])/c["f"],np.ones_like(U)],-1).reshape(-1,3)@c["R"]; Dd/=np.linalg.norm(Dd,axis=1)[:,None]
tt=np.full(len(Dd),2.0); viv=np.ones(len(Dd),bool); hit=np.zeros(len(Dd),bool)
for _ in range(120):
    i=np.nonzero(viv)[0]
    if not len(i): break
    g=C._par_paquets(f_haut,c["pos"]+tt[i,None]*Dd[i]); h=g<.004; hit[i[h]]=1; viv[i[h]]=0; j=i[~h]; tt[j]+=np.clip(g[~h]*.6,.006,.5); viv[j[tt[j]>32]]=0
P_=c["pos"]+tt[:,None]*Dd; N=np.zeros_like(P_); i=np.nonzero(hit)[0]; N[i]=_n2(C.gradient(f_haut,P_[i],.012)); s=np.where(hit,50+190*np.clip(N@_n(np.array([-.5,.2,.8])),0,1)+15*N[:,1],250).clip(0,255); a=Image.fromarray(s.reshape(H,W).astype(np.uint8)).convert("RGB")
b=Image.open("H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/references_930/photos_utilisateur_2512/930_prise_de_main_silhouette.jpg").convert("RGB").crop((0,800,1171,1900)).resize((W,H)); Image.fromarray(np.hstack([np.array(b),np.array(a)])).save(PF+"_photo.png")
