# -*- coding: utf-8 -*-
"""Bandes perpendiculaires au contour du cone : photo depliee le long de la silhouette du modele (repere helice)."""
from cote import *
from PIL import ImageOps
def meridien(aT=None,L=None,R=None,f=None,n=400):
    aT=K.A_CONE_AV if aT is None else aT; L=L or K.L_CONE; R=R or K.R_CONE; s=np.linspace(0,1,n)**2
    r=R*(f(s) if f else K._fc(np.sqrt(s))); return aT-s*L, r
def silhouette(V,a,r,cote_,m=720):
    """points de silhouette (haut ou bas) : pour chaque station, le point du cercle le plus loin de l'axe projete"""
    t=np.linspace(0,2*np.pi,m,endpoint=False); ax=vproj(V,np.stack([0*a,0*a,a],1)); d=ax[-1]-ax[0]; d/=np.linalg.norm(d); nrm=np.array([-d[1],d[0]]); 
    if nrm[1]>0: nrm=-nrm       # nrm vers le haut de l'image
    P=[]
    for ai,ri in zip(a,r):
        q=vproj(V,np.stack([ri*np.cos(t),ri*np.sin(t),0*t+ai],1)); h=(q-ax[0])@nrm; P.append(q[h.argmax() if cote_=='h' else h.argmin()])
    return np.array(P),nrm
def bande(k,V,C,cote_,demi=40,ech=4,a0=None,a1=None):
    """image : colonnes = stations a de a0 (avant) a a1, lignes = ecart a la silhouette du modele (px, positif = dehors, en haut)"""
    a,r=meridien(); Q,nrm=silhouette(V,a,r,cote_); s=np.r_[0,np.cumsum(np.hypot(*np.diff(Q,axis=0).T))]; S=np.arange(0,s[-1],1/ech)
    P=np.stack([np.interp(S,s,Q[:,i]) for i in (0,1)],1); T=np.gradient(P,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]; N=np.stack([-T[:,1],T[:,0]],1); sg=nrm if cote_=='h' else -nrm; N*=np.sign(N@sg)[:,None]
    E=np.arange(demi,-demi,-1/ech); G=P[None]+E[:,None,None]*N[None]
    # projection photo
    x0,y0=G[...,0].min()-5,G[...,1].min()-5; x1,y1=G[...,0].max()+5,G[...,1].max()+5
    X,Y=G[...,0],G[...,1]; q=np.stack([(X-V["W"]/2)/V["f"],-(Y-V["H"]/2)/V["f"],-np.ones_like(X)],-1); d=q@V["B"]; c=d@C["R"].T; u,v=c[...,0]/c[...,2],c[...,1]/c[...,2]; kk=1+C["k1"]*(u*u+v*v); im=photo(k); ex,ey=im.shape[1]/C["w"],im.shape[0]/C["h"]
    px=(C["w"]/2+C["f"]*u*kk)*ex-.5; py=(C["h"]/2+C["f"]*v*kk)*ey-.5; J=np.stack([map_coordinates(im[...,i],[py,px],order=1,cval=128) for i in range(3)],-1).clip(0,255).astype(np.uint8)
    return J,S,np.interp(S,s,a),E
def fais(k,n=3000,ech=2,demi=35,C=None):
    C=C or cam_hel(k); az,el,r,d=reglage(C["pos"],(0,0,0),n,n); V=vcam(az,el,r,(0,0,0),n,n); T=[]
    pxin=V["f"]/d
    for c in 'hb':
        J,S,A,E=bande(k,V,C,c,demi=demi,ech=ech); im=ImageOps.autocontrast(Image.fromarray(J),cutoff=1); im=im.resize((im.width,im.height*2),Image.LANCZOS); d_=ImageDraw.Draw(im)
        for e in range(-demi+5,demi,5 if demi<30 else 10):
            y=(demi-e)*ech*2; d_.line([(0,y),(im.width,y)],fill=(0,255,0) if e==0 else (255,255,0),width=1); d_.text((2,y),str(e),fill=(255,0,0))
        for a in range(21,-4,-1):
            i=np.abs(A-a).argmin(); d_.line([(i,0),(i,im.height)],fill=(255,255,0),width=1); d_.text((i+2,2),str(a),fill=(255,0,0))
        T.append(im)
    w=max(t.width for t in T); I=Image.new('RGB',(w,sum(t.height for t in T)+10),(255,0,255)); I.paste(T[0],(0,0)); I.paste(T[1],(0,T[0].height+10)); print(k,'px/in',round(pxin,2),I.size); return I
