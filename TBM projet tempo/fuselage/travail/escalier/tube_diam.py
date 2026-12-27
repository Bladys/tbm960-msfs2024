# diametre du tube : bords a mi-hauteur, bande etroite redressee sur l'axe propre a chaque photo
import sys; sys.path.insert(0,".")
import numpy as np
import pj, mouv_fus_escalier as K
from tube_bords import SRC
AX={"fhahf651":(8.42,-3.75),"n960dh":(8.99,-2.76),"n2_H":(8.58,-1.0)}      # y racine, y bout, a = A_R : axe propre a chaque photo (tube_axe.py)
def bande(ph,s0,ds=.35,n=40,em=1.0,ne=401):
    y0_,y1_=AX[ph]; A,B=np.array([25.86,y0_,K.A_R]),np.array([41.40,y1_,K.A_R]); d=(B-A)/np.linalg.norm(B-A)
    im,x0,y0,k=SRC[ph]; im=np.asarray(im).astype(float); c=pj.C[ph]; s=np.linspace(s0-ds,s0+ds,n); P=A+s[:,None]*d; q=(pj.px(ph,P)-(x0,y0))*k; t=q[-1]-q[0]; t/=np.linalg.norm(t); nn=np.array([-t[1],t[0]]); ech=c["f"]*k/np.abs((P-np.array(c["pos"]))@np.array(c["R"])[2]); e=np.linspace(-em,em,ne)
    U=q[:,None,:]+nn*(e[None,:,None]*ech[:,None,None]); x,y=U[...,0],U[...,1]; i,j=np.clip(x.astype(int),0,im.shape[1]-2),np.clip(y.astype(int),0,im.shape[0]-2); a,b=(x-i)[...,None],(y-j)[...,None]; z=(im[j,i]*(1-a)+im[j,i+1]*a)*(1-b)+(im[j+1,i]*(1-a)+im[j+1,i+1]*a)*b; return e,z.mean(0).mean(1),ech.mean()
print("F-HAHF, fond sombre : bords a mi-hauteur entre le fond et le palier voisin du tube")
W=[]
for s0 in np.arange(3,18.1,1.0):
    e,l,k=bande("fhahf651",s0); fond0=np.median(l[(e>-1)&(e<-.75)]); fond1=np.median(l[(e>.75)&(e<1)]); m=l.max(); ic=int(np.argmax(l))
    # palier : premier plateau en partant du bord exterieur (la pente s'annule)
    def bord(sens):
        L=l if sens<0 else l[::-1]; E=e if sens<0 else e[::-1]; f=fond0 if sens<0 else fond1; g=np.gradient(L); i0=np.argmax(L>f+12)                    # entree
        ip=i0+np.argmax(g[i0+5:]<=max(.1*g[i0:i0+60].max(),.02))+5; h=(f+L[ip])/2; ih=i0-8+np.argmax(L[max(i0-8,0):]>h); return E[ih],L[ip]
    a,pa=bord(-1); b,pb=bord(1); W.append(b-a); print("  s %4.1f  bords %.2f %.2f  largeur %.2f in (%.1f px)  paliers %d %d fonds %d %d"%(s0,a,b,b-a,(b-a)*k,pa,pb,fond0,fond1))
print("  mediane %.3f"%np.median(W))
for s0 in (.8,1.5,2.5,3.5,4.5):
    e,l,k=bande("n2_H",s0,.2); print("N2PD s %.1f"%s0,"%.0f px/in"%k," ".join("%.2f:%d"%(e[i],l[i]) for i in range(60,345,8)))
