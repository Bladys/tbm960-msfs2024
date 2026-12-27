# -*- coding: utf-8 -*-
"""photo deroulee sur la pale : abscisse = distance au bord d'attaque le long de la corde (pouces), ordonnee = rayon R. face avant"""
import sys; sys.dont_write_bytecode=True
sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/relecture_nez/helice")
from cote import *
def deroule(k,num,face,r0,r1,ppi=40,x0=-.6,x1=10.8,dx=0.0):
    """num : numero de pale (0..4) ; face 'av' = extrados (face avant) ou 'ar' ; renvoie image RGB, lignes R de r1 (haut) a r0"""
    C=cam_hel(k); p=POSE[k]; R_=np.arange(r1,r0,-1/ppi); S=np.arange(x0,x1,1/ppi); H=[]
    for r in R_:
        ex,inn=K.section(r,60); L=ex if face=='av' else inn; a=ex[0]; f=(ex[-1]+inn[-1])/2; u=(f-a)/np.hypot(*(f-a)); s=(L-a)@u; o=np.argsort(s)
        P2=np.stack([np.interp(S,s[o],L[o,0]),np.interp(S,s[o],L[o,1])],1); hors=S<0; P2[hors]=a+S[hors,None]*u; c=np.hypot(*(f-a)); hb=S>c; P2[hb]=f+(S[hb,None]-c)*u; H.append(np.c_[P2,np.full(len(S),r)])
    H=np.array(H); X=pale(p[0]+72*num,p[1],H.reshape(-1,3)); q=proj(C,X); im=photo(k); ex_,ey=im.shape[1]/C["w"],im.shape[0]/C["h"]
    J=np.stack([map_coordinates(im[...,i],[q[:,1]*ey-.5,q[:,0]*ex_-.5],order=1,cval=128) for i in range(3)],-1).reshape(len(R_),len(S),3); return J,R_,S
def montre(J,R_,S,ppi,g=1.6,lig=True,auto=True):
    a=J/255.
    if auto: lo,hi=np.percentile(a,1),np.percentile(a,99); a=((a-lo)/(hi-lo)).clip(0,1)
    im=Image.fromarray((255*a**(1/g)).astype(np.uint8)); d=ImageDraw.Draw(im)
    if lig:
        for s in range(0,int(S[-1])+1):
            x=(s-S[0])*ppi; d.line([(x,0),(x,im.height)],fill=(255,255,0)); d.text((x+2,2),str(s),fill=(255,0,0))
        for r in range(int(np.ceil(R_[-1])),int(R_[0])+1):
            y=(R_[0]-r)*ppi; d.line([(0,y),(im.width,y)],fill=(255,255,0) if r%5 else (255,0,0)); d.text((2,y+1),"R%d"%r,fill=(255,0,0))
    return im
if __name__=="__main__":
    k,num,face,r0,r1,ppi=sys.argv[1],int(sys.argv[2]),sys.argv[3],float(sys.argv[4]),float(sys.argv[5]),float(sys.argv[6]); x1=float(sys.argv[8]) if len(sys.argv)>8 else 10.8; g=float(sys.argv[9]) if len(sys.argv)>9 else 1.6
    J,R_,S=deroule(k,num,face,r0,r1,ppi,x1=x1); im=montre(J,R_,S,ppi,g); im.save(sys.argv[7]); print(im.size)
