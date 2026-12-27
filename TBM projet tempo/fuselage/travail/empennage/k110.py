# k110.py : rendu g06 et photo redresses cote a cote, memes releves (boudin, fente) sur les deux
import numpy as np, sys
from PIL import Image, ImageDraw
import k103
from k103 import u,v,O,nat
nom=sys.argv[1] if len(sys.argv)>1 and sys.argv[1].startswith("g06") else "g06_tout"
Rr=Image.open("vues/r_%s.png"%nom).convert("RGB"); kx=Rr.width/400
def redresse(I,ech_,x0,y0,x1,y1,s):  # I couvre la photo avec ech_ px par px natif, origine (ox,oy)
    k,ox,oy=ech_; W,H=int((x1-x0)*s),int((y1-y0)*s); o=(O+u*x0+v*y0-[ox,oy])*k; return I.transform((W,H),Image.AFFINE,(u[0]*k/s,v[0]*k/s,o[0],u[1]*k/s,v[1]*k/s,o[1]),Image.BICUBIC)
P=lambda *a: redresse(k103.I,(1,0,0),*a); R=lambda *a: redresse(Rr,(kx,720,690),*a)
def grille(im,x0,y0,s):
    d=ImageDraw.Draw(im)
    for k in range(int(np.ceil(x0/10)*10),int(x0+im.width/s)+1,10): d.line([((k-x0)*s,0),((k-x0)*s,8)],fill=(255,0,0),width=2)
    for k in range(int(np.ceil(y0/5)*5),int(y0+im.height/s)+1,5): d.line([(0,(k-y0)*s),(6 if k%10 else 14,(k-y0)*s)],fill=(0,255,0),width=2)
    return im
if __name__=="__main__":
    a=(8,22,388,124,4.9); p,r=grille(P(*a),8,22,4.9),grille(R(*a),8,22,4.9); q=Image.new("RGB",(p.width,2*p.height+6)); q.paste(p,(0,0)); q.paste(r,(0,p.height+6)); q.save("ref/q5.jpg",quality=93); print(q.size)
