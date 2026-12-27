# dessin.py <sortie.png> <axe> <x0> <x1> <y0> <y1> <val1> [val2 ...] : coupes cote a cote, une couleur par piece
import sys; sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/nez3/haut2/outils")
from coupe import *
from PIL import Image, ImageDraw
def dessine(L,sortie,axe,x0,x1,y0,y1,vals,larg=640,choix=None,etat=None):
    k=larg/(x1-x0); h=int((y1-y0)*k); im=Image.new("RGB",((larg+10)*len(vals),h+190),"white"); u=(0 if axe==2 else 2); col=[(200,0,0),(0,110,0),(0,0,200),(190,110,0),(140,0,140),(0,140,150),(90,90,90),(230,80,160),(60,60,0),(0,0,0)]
    for j,val in enumerate(vals):
        d=ImageDraw.Draw(im); ox=j*(larg+10); i=0; d.rectangle((ox,0,ox+larg,h),outline=(180,180,180)); d.text((ox+5,h+3),"%s = %.2f"%("xya"[axe],val),fill=(0,0,0))
        for n,(c,t,os_,mod,m,mat) in sorted(L.items()):
            if choix and not any(q in n for q in choix): continue
            S=coupe(c,t,axe,val)
            if not len(S): continue
            P=np.stack([(S[:,:,u]-x0)*k,(y1-S[:,:,1])*k],2); dedans=((P[:,:,0]>0)&(P[:,:,0]<larg)&(P[:,:,1]>0)&(P[:,:,1]<h)).any(1)
            if not dedans.any(): continue
            c_=col[i%10]; 
            for a,b in P[dedans]: d.line((ox+np.clip(a[0],0,larg),a[1],ox+np.clip(b[0],0,larg),b[1]),fill=c_,width=2)
            d.text((ox+5+(i%3)*210,h+18+14*(i//3)),n[:30],fill=c_); i+=1
    im.save(W+"img/"+sortie); print(im.size)
if __name__=="__main__":
    A=sys.argv[1:]; L=charge(W+"t/train_c.npz"); N=charge(W+"t/nez.npz"); L.update({k:v for k,v in N.items() if k not in L}); dessine(L,A[0],int(A[1]),*[float(x) for x in A[2:6]],[float(x) for x in A[6:]])
