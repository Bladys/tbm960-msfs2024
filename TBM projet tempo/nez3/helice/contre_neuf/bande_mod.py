# -*- coding: utf-8 -*-
"""meme deroule que bande_ba.py mais sur l'image du modele (visionneur, meme camera), et mise cote a cote"""
from bande_ba import *
def deroule_mod(k,num,face,r0,r1,ppi=40,x0=-.6,x1=10.8,dos='vue1',n=3000):
    C=cam_hel(k); az,el,r,d=reglage(C["pos"],(0,0,0),n,n); V=vcam(az,el,r,(0,0,0),n,n); p=POSE[k]; R_=np.arange(r1,r0,-1/ppi); S=np.arange(x0,x1,1/ppi); H=[]
    for r in R_:
        ex,inn=K.section(r,60); L=ex if face=='av' else inn; a=ex[0]; f=(ex[-1]+inn[-1])/2; u=(f-a)/np.hypot(*(f-a)); s=(L-a)@u; o=np.argsort(s)
        P2=np.stack([np.interp(S,s[o],L[o,0]),np.interp(S,s[o],L[o,1])],1); hors=S<0; P2[hors]=a+S[hors,None]*u; c=np.hypot(*(f-a)); hb=S>c; P2[hb]=f+(S[hb,None]-c)*u; H.append(np.c_[P2,np.full(len(S),r)])
    H=np.array(H); X=pale(p[0]+72*num,p[1],H.reshape(-1,3)); q=vproj(V,X); im=np.asarray(Image.open(D+'/%s/%s_hel.png'%(dos,k)).convert('RGB')).astype(np.float32)
    J=np.stack([map_coordinates(im[...,i],[q[:,1]-.5,q[:,0]-.5],order=1,cval=128) for i in range(3)],-1).reshape(len(R_),len(S),3); return J,R_,S
if __name__=="__main__":
    k,num,face,r0,r1,ppi=sys.argv[1],int(sys.argv[2]),sys.argv[3],float(sys.argv[4]),float(sys.argv[5]),float(sys.argv[6]); x1=float(sys.argv[8]) if len(sys.argv)>8 else 10.8; g=float(sys.argv[9]) if len(sys.argv)>9 else 1.6; gm=float(sys.argv[10]) if len(sys.argv)>10 else g
    J,R_,S=deroule(k,num,face,r0,r1,ppi,x1=x1); A=montre(J,R_,S,ppi,g); J,R_,S=deroule_mod(k,num,face,r0,r1,ppi,x1=x1); B=montre(J,R_,S,ppi,gm)
    I=Image.new('RGB',(2*A.width+10,A.height),(255,0,255)); I.paste(A,(0,0)); I.paste(B,(A.width+10,0)); I.save(sys.argv[7]); print(I.size)
