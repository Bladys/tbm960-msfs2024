import os,sys,numpy as np,collections
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
T="H:/TBM 980/TBM 960/TBM projet tempo/refonte"; os.environ["RS_TRAVAIL"]=T+"/raccords/controle_livrees/travail"
sys.path.insert(0,T+"/livree/outils"); import avion as A, rendu as R
NEW=T+"/livree/sortie/Raystudio_N530VX/texture"
L=A.complet(modules=("TBM960_AILE_GAUCHE",),garde=lambda m,n,ma,al: "CLIC" not in ma and "COLLISION" not in ma)
S=R.Scene(L,nom="pk"); W,H=800,520
cache={}
def tex(n):
    if n not in cache:
        p=NEW+"/"+n
        if not os.path.exists(p): p=A.TEXTURES+"/"+n
        cache[n]=np.asarray(Image.open(p).convert("RGB"))
    return cache[n]
def vue(nom,o,v,ch,so):
    K=R.cam(o,v,ch); X=S.lance(K,W,H); X1=S.lance(K,W,H,True)
    im,_=R.rendu(S,K,W,H,R.Tex([NEW,R.TEX]),fond=(.95,.95,.95),soleil=so,passes=(X,X1))
    tri,u,v_,d=X; br=(im.astype(int).min(2)>150)&(tri>=0)
    ys,xs=np.nonzero(br)
    w=np.stack([1-u[br]-v_[br],u[br],v_[br]],1); t=tri[br]; uv=np.einsum("pk,pkc->pc",w,L.UV[t])
    cnt=collections.defaultdict(list)
    for i in range(len(t)):
        g=L.groupes[L.g[t[i]]]
        if g["alb"]:
            a=tex(g["alb"]); n=a.shape[0]; col=a[int((uv[i,1]%1)*n)%n, int((uv[i,0]%1)*n)%n]
        else: col=(np.array(g["facteur"][:3])**(1/2.2)*255).astype(int)
        met=rug=-1
        if g["comp"]:
            c=tex(g["comp"]); n=c.shape[0]; q=c[int((uv[i,1]%1)*n)%n, int((uv[i,0]%1)*n)%n]; rug,met=int(q[1]),int(q[2])
        cnt[(g["noeud"],g["mat"],(g["alb"] or "-")[7:-9])].append((*col,rug,met,*L.P[t[i]].mean(0)))
    print("=== ",nom,": pixels clairs sur l'avion",len(t))
    for k,l in sorted(cnt.items(),key=lambda k:-len(k[1]))[:6]:
        l=np.array(l,float); print("  %-52s %5d px  couleur texture %s rug %d metal %d  x %.0f..%.0f y %.0f..%.0f a %.0f..%.0f"%(k,len(l),np.median(l[:,:3],0).astype(int),np.median(l[:,3]),np.median(l[:,4]),l[:,5].min(),l[:,5].max(),l[:,6].min(),l[:,6].max(),l[:,7].min(),l[:,7].max()))
def point(o,v,ch,px,py):
    K=R.cam(o,v,ch); tri,u,v_,d=S.lance(K,W,H)
    seen={}
    for dy in range(-6,7):
        for dx in range(-6,7):
            t=tri[py+dy,px+dx]
            if t<0: continue
            g=L.groupes[L.g[t]]; w=np.array([1-u[py+dy,px+dx]-v_[py+dy,px+dx],u[py+dy,px+dx],v_[py+dy,px+dx]]); uv=w@L.UV[t]
            col=None; rm=None
            if g["alb"]:
                a=tex(g["alb"]); n=a.shape[0]; col=a[int((uv[1]%1)*n)%n,int((uv[0]%1)*n)%n]
                if g["comp"]: c=tex(g["comp"]); m=c.shape[0]; rm=c[int((uv[1]%1)*m)%m,int((uv[0]%1)*m)%m][1:]
            k=(g["noeud"],g["mat"][7:])
            seen.setdefault(k,[]).append((*(col if col is not None else (0,0,0)),*(rm if rm is not None else (-1,-1)),*L.P[t].mean(0)))
    for k,l in sorted(seen.items(),key=lambda k:-len(k[1])):
        l=np.array(l,float); print("  ",k,len(l),"couleur",np.median(l[:,:3],0).astype(int),"rug/metal",np.median(l[:,3:5],0).astype(int),"x %.1f y %.1f a %.1f"%tuple(np.median(l[:,5:],0)))
print("socle de meche (vue dessous) :"); point((245,-35,-215),(222,0,-172),.14,332,108)
S.ferme()
