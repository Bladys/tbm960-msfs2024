# zbl.py : zooms de la vue arriere BL7C0508 avec des lignes H projetees ; rayons et intersections
import cambl as C, numpy as np
from cambl import *
from PIL import ImageFont
Image.MAX_IMAGE_PIXELS=None; IMG=Image.open(SRC).convert("RGB"); V=C.V; FO=ImageFont.truetype("C:/Windows/Fonts/arial.ttf",15); RR=Rot.from_rotvec(V[1:4]).as_matrix(); FF=float(np.exp(V[0])*1000); POS=np.array(V[4:7])
PR,DR=float(V[7]),float(V[8]); MP=M.pose(None,dict(direction=DR,profondeur=PR,tab_dir=0,tab_prof=0))
def bouge(P,g): return F.applique(MP[g],np.asarray(P,float))
def px(P): return pr(V,np.asarray(P,float))
def rayon(uv):
    uv=np.atleast_2d(np.asarray(uv,float)); d=np.c_[(uv-[W0/2,H0/2])/FF,np.ones(len(uv))]@RR; return POS,d/np.linalg.norm(d,axis=1)[:,None]
def plan(uv,n,d):
    o,D=rayon(uv); n=np.asarray(n,float); return o+D*((d-o@n)/(D@n))[:,None]
def zoom(c,demi,larg,L=(),sortie=None,ratio=.6,ep=1,pixels=False):
    c=np.asarray(c,float) if pixels else px([c])[0]; x0,x1=c[0]-demi,c[0]+demi; y0,y1=c[1]-demi*ratio,c[1]+demi*ratio; im=IMG.transform((larg,int(larg*ratio)),Image.EXTENT,(x0,y0,x1,y1),Image.BICUBIC); d=ImageDraw.Draw(im); k=larg/(x1-x0)
    for it in L:
        p=(px(it[1])-[x0,y0])*k; q=[tuple(a) for a in p]
        if len(it)>2 and it[2]=="pts":
            for a in q: d.ellipse([a[0]-3,a[1]-3,a[0]+3,a[1]+3],outline=it[0])
        else: d.line(q,fill=it[0],width=ep)
        if len(it)>3: d.text((q[0][0]+3,q[0][1]+3),it[3],fill=it[0],font=FO)
    pas=max(1,round((x1-x0)/10/5)*5)
    for u in np.arange(np.ceil(x0/pas)*pas,x1,pas): d.line([((u-x0)*k,0),((u-x0)*k,8)],fill=(255,0,0)); d.text(((u-x0)*k+2,0),"%d"%u,fill=(255,0,0),font=FO)
    for w in np.arange(np.ceil(y0/pas)*pas,y1,pas): d.line([(0,(w-y0)*k),(8,(w-y0)*k)],fill=(255,0,0)); d.text((2,(w-y0)*k+1),"%d"%w,fill=(255,0,0),font=FO)
    if sortie: im.save(sortie,quality=92)
    return im
def planche(ims,sortie,col=2):
    w=max(i.width for i in ims); hs=[max(i.height for i in ims[r:r+col]) for r in range(0,len(ims),col)]; out=Image.new("RGB",(w*col,sum(hs)),(20,20,20)); y=0
    for r in range(0,len(ims),col):
        for j,i in enumerate(ims[r:r+col]): out.paste(i,(j*w,y))
        y+=hs[r//col]
    out.save(sortie,quality=90); print(sortie,out.size)
