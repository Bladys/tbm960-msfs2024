import sys; sys.argv=["x"]; sys.path.insert(0,"H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/planche_cotes/travail")
import numpy as np, ortho as O
from PIL import Image, ImageDraw
from scipy.ndimage import map_coordinates
def vertical(k,a0,x0,x1,y0,y1,e,g=1.,pente=0.):
    """photo k ramenee sur le plan a = a0 + pente*(y - 3) ; x de gauche (x0) a droite (x1 < x0), en pouces ; e pixels par pouce"""
    W,H=int((x0-x1)*e),int((y1-y0)*e); xx,yy=np.meshgrid(x0-(np.arange(W)+.5)/e, y1-(np.arange(H)+.5)/e); X=np.stack([xx.ravel(),yy.ravel(),a0+pente*(yy.ravel()-3)],1); q=O.proj(O.C[k],O.Pinv(X)); A=O.photo(k)
    o=np.stack([map_coordinates(A[...,i],[q[:,1]-.5,q[:,0]-.5],order=1,mode="constant") for i in range(3)],1).reshape(H,W,3); im=Image.fromarray((255*(np.clip(o,0,255)/255)**(1/g)).astype(np.uint8)); d=ImageDraw.Draw(im)
    for x in np.arange(np.ceil(x1),x0,1): X_=(x0-x)*e; d.line([(X_,0),(X_,H)],fill=(120,140,60)); d.text((X_+2,1),"%g"%x,font=O.F,fill=(255,255,0))
    for y in np.arange(np.ceil(y0*2)/2,y1,.5): Y_=(y1-y)*e; d.line([(0,Y_),(W,Y_)],fill=(120,140,60)); d.text((2,Y_+1),"%g"%y,font=O.F,fill=(0,255,255))
    return im
if __name__=="__main__":
    ims=[vertical("D",-114.05,23,2,1.2,5.2,68,2.8),vertical("E",-114.05,23,2,1.2,5.2,68,1.9)]
    S=Image.new("RGB",(ims[0].width,sum(i.height for i in ims)+8)); y=0
    for i in ims: S.paste(i,(0,y)); y+=i.height+8
    S.save("vert_dessous.png"); print(S.size)
