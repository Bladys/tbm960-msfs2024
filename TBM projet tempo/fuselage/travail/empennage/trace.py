# trace.py : dessine des lignes H sur un zoom d'une photo calee (les 5 cameras + N90KJ)
from ortho import *
import cam90
N90=Image.open(W+"recherche/photos/vues/N90KJ_tail.jpg").convert("RGB")
def px(ph,P):
    if ph=="n90": return cam90.pr(cam90.V,P)[0]
    return pix(ph,P)
def zoom(ph,centre,demi,larg,L,sortie=None,ep=1,ratio=.6):
    """centre : point H ; demi : demi-largeur en pixels photo ; L : liste (couleur, points H[, style])"""
    c=px(ph,np.array([centre],float))[0]; x0,x1=c[0]-demi,c[0]+demi; y0,y1=c[1]-demi*ratio,c[1]+demi*ratio
    if ph=="n90": src=N90; kx=1.0; ky=1.0
    else: I=img(ph); src=Image.fromarray(I.astype(np.uint8)); kx=I.shape[1]/CAMS[ph]["w"]; ky=I.shape[0]/CAMS[ph]["h"]
    im=src.transform((larg,int(larg*ratio)),Image.EXTENT,(x0*kx,y0*ky,x1*kx,y1*ky),Image.BICUBIC); d=ImageDraw.Draw(im); k=larg/(x1-x0)
    for it in L:
        p=(px(ph,np.asarray(it[1],float))-[x0,y0])*k; q=[tuple(a) for a in p]
        if len(it)>2 and it[2]=="pts":
            for a in q: d.ellipse([a[0]-3,a[1]-3,a[0]+3,a[1]+3],outline=it[0])
        else: d.line(q,fill=it[0],width=ep)
    d.text((4,4),ph,fill=(255,0,0),font=FO)
    if sortie: im.save(sortie,quality=92)
    return im
def planche(ims,sortie,col=2):
    w=max(i.width for i in ims); hs=[max(i.height for i in ims[r:r+col]) for r in range(0,len(ims),col)]; out=Image.new("RGB",(w*col,sum(hs)),(20,20,20)); y=0
    for r in range(0,len(ims),col):
        for j,i in enumerate(ims[r:r+col]): out.paste(i,(j*w,y))
        y+=hs[r//col]
    out.save(sortie,quality=90); print(sortie,out.size)
if __name__=="__main__":
    D=W+"travail/empennage/ref/"; x=np.linspace(8,95,30)
    A=np.c_[x,21.2+.114*x,-353.45-.0407*x]; B=np.c_[x,21.2+.114*x,-352.2-.070*x]; m=np.array([-1,1,1]); ims=[]
    for ph,c,dm in (("fhahf554",(50,27,-356),260),("n90",(-50,27,-356),260),("n961pg",(-50,27,-356),450),("n960dh",(50,27,-356),330),("n330kt",(35,26,-355),380)):
        s=1 if c[0]>0 else m; ims.append(zoom(ph,c,dm,950,[((255,0,0),A*s),((0,255,0),B*s)]))
    planche(ims,D+"t_ba.jpg",2)
