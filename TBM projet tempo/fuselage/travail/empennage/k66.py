# k66.py : essai de sections plus carrées en bas, au bout du cône : contours sur N2PD de derrière et de profil, RIAT, D-FBNV
import numpy as np, sys
from sansblender import E
from k39 import cam,J,SRC,Image,ImageDraw
from k59 import ray,B as JB
S=E.S; anc=E._coque
def lisse(k): k=np.clip(k,0,1); return k*k*(3-2*k)
PAR=dict(n1=5.0,a0=-377.5,a1=-385.5,b0=-389.3,b1=-390.0,p=1.0)
def n_bas(a,P=PAR):
    base=2.0+.5*np.clip((a+384)/20,0,1); k=np.clip((P["a0"]-a)/(P["a0"]-P["a1"]),0,1)**P["p"]; k=lisse(k)*(1-lisse((P["b0"]-a)/(P["b0"]-P["b1"]))); return base+(P["n1"]-base)*k
def coque_n(th,a,nb):
    c,s=np.cos(th),np.sin(th); n=np.where(c>0,E._CN(np.maximum(a,E.A_CUL)),nb(a)); yc,yt=E._CY(a),E._CT(a); k=np.clip((-388-a)/12,0,1); k=k*k*(3-2*k); y=np.where(c>0,yc+(yt+.38*k-yc)*np.abs(c)**(2/n),yc-(yc-E._CB(a))*np.abs(c)**(2/n))
    r=np.maximum(.25*k,1e-9); y=np.where(y>yt-r,yt-r*np.exp(-np.maximum(y-yt+r,0)/r),y); q=np.stack([E._CW(a)*np.sign(s)*np.abs(s)**(2/n),y,a],-1); k=np.clip((E.A_CONE-a)/7.0,0,1); k=(k*k*(3-2*k))[...,None]; return np.where(k<=0,S.point(th,a),np.where(k<1,(1-k)*S.point(th,a)+k*q,q))
def contour(n,f,a,th,e=1e-3):
    P,c=cam(n); pos=np.array(c["pos"]); T,A=np.meshgrid(th,a); Q=f(T,A); N=np.cross(f(T,A+e)-f(T,A-e),f(T+e,A)-f(T-e,A)); N/=np.maximum(np.linalg.norm(N,axis=-1),1e-15)[...,None]; C=np.stack([0*A,E._CY(np.clip(A,E.A_CUL,E.A_CONE)),A],-1); N=np.where(((Q-C)*N).sum(-1)[...,None]<0,-N,N); V=Q-pos; V/=np.linalg.norm(V,axis=-1)[...,None]; s=(N*V).sum(-1); p=P(Q.reshape(-1,3)).reshape(T.shape+(2,)); L=[]
    for i in range(len(a)):
        for j in np.where(np.sign(s[i,:-1])!=np.sign(s[i,1:]))[0]: k=s[i,j]/(s[i,j]-s[i,j+1]); L.append((a[i],np.degrees(th[j]+k*(th[j+1]-th[j])),*(p[i,j]*(1-k)+p[i,j+1]*k)))
    return np.array(L)
CD=np.array([(3829.0,1764.1),(3834.6,1757.2),(3840.3,1752.0),(3846.1,1748.0),(3851.9,1744.5),(3857.6,1741.0),(3863.4,1737.6),(3869.2,1733.9),(3874.9,1730.3),(3880.7,1726.6),(3884.7,1722.6),(3887.2,1709.4),(3880.7,1703.6),(3885.3,1699.0),(3895.7,1689.2),(3907.2,1678.2),(3924.5,1660.9)])      # contour droit mesuré, N2PD de derrière
if __name__=="__main__":
    for t in sys.argv[1:]: k,v=t.split("="); PAR[k]=float(v)
    nb=lambda a:n_bas(a,PAR); f=lambda T,A:coque_n(T,A,nb); th=np.radians(np.arange(-180.2,180.3,1.0)); a=np.r_[np.arange(-402,-391,.5),np.arange(-391,-389,.1),np.arange(-389,-365.4,.5)]; L=[]
    for n,box,z,g in (("bl",(3730,1620,3950,1850),7,.7),("p2",(3380,1280,3620,1420),6,.7),("ri",(4900,2170,5190,2350),5,.55),("ds",(345,1060,535,1170),7,.75)):
        im=Image.open("../../recherche/empennage/photos/"+SRC[n]).convert("RGB"); k=im.size[0]/J[n]["w"]; q=im.crop(box).resize(((box[2]-box[0])*z,(box[3]-box[1])*z),Image.BICUBIC); q=Image.fromarray((255*(np.asarray(q)/255.)**g).astype(np.uint8)); d=ImageDraw.Draw(q)
        for fn,col in ((anc,(255,60,60)),(f,(0,255,0))):
            C=contour(n,fn,a,th)
            for aa,t,u,v in C:
                x,y=(u*k-box[0])*z,(v*k-box[1])*z
                if 0<x<q.width and 0<y<q.height: d.ellipse([x-2,y-2,x+2,y+2],fill=col); (abs(aa/5-round(aa/5))<.01 and col[1]>200) and d.text((x+8,y-4),"%d/%d"%(aa,t),fill=col)
            if n=="bl" and fn is f:
                C=C[C[:,1]<0]; e=np.hypot(CD[:,None,0]-C[None,:,2],CD[:,None,1]-C[None,:,3]).min(1); print("ecarts au contour droit, px :",e.round(1).tolist())
            P,_=cam(n); t=np.radians(np.arange(95,266,3)); ya=fn(t,np.full(len(t),-386.05)); ya=fn(t,-386.05-.12*(18-ya[:,1])); p=P(ya)*k; d.line([((x-box[0])*z,(y-box[1])*z) for x,y in p],fill=col,width=1)
        L.append(q)
    W=max(L[0].width,L[2].width)+4; o=Image.new("RGB",(W+max(L[1].width,L[3].width),max(L[0].height+L[2].height,L[1].height+L[3].height)+4)); o.paste(L[0],(0,0)); o.paste(L[2],(0,L[0].height+4)); o.paste(L[1],(W,0)); o.paste(L[3],(W,L[1].height+4)); o.save("ref/q4.jpg",quality=90); print(o.size)
