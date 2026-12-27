# profils de luminance transversaux du tube, moyennes sur 1 in, sur les trois photos
import sys, json; sys.path.insert(0,".")
import numpy as np
from PIL import Image
import pj, mouv_fus_escalier as K
v=json.load(open("n2_vues.json",encoding="utf8"))["vues"]["n2_rampe"]; r=Image.open("ref/n2_rampe.jpg").convert("RGB")
SRC={"fhahf651":(Image.open("../../pointage/photos/fhahf651.jpg").convert("RGB"),0,0,1.0),"n960dh":(Image.open("../../pointage/photos/n960dh.jpg").convert("RGB"),0,0,1.0),"n2_H":(r,v["x0"],v["y0"],r.width/v["w"])}
A,B=np.array([*K.R_RAC,K.A_R]),np.array([*K.R_BOUT,K.A_R]); d=(B-A)/np.linalg.norm(B-A)
def bande(ph,s0,ds=.5,n=60,em=1.3,ne=131):
    im,x0,y0,k=SRC[ph]; im=np.asarray(im).astype(float); c=pj.C[ph]; s=np.linspace(s0-ds,s0+ds,n); P=A+s[:,None]*d; q=(pj.px(ph,P)-(x0,y0))*k; t=q[-1]-q[0]; t/=np.linalg.norm(t); nn=np.array([-t[1],t[0]]); ech=c["f"]*k/np.abs((P-np.array(c["pos"]))@np.array(c["R"])[2]); e=np.linspace(-em,em,ne)
    U=q[:,None,:]+nn*(e[None,:,None]*ech[:,None,None]); x,y=U[...,0],U[...,1]; i,j=np.clip(x.astype(int),0,im.shape[1]-2),np.clip(y.astype(int),0,im.shape[0]-2); a,b=(x-i)[...,None],(y-j)[...,None]; z=(im[j,i]*(1-a)+im[j,i+1]*a)*(1-b)+(im[j+1,i]*(1-a)+im[j+1,i+1]*a)*b; return e,z.mean(0)
if __name__=="__main__":
    for ph,S in (("fhahf651",(1.5,4,7,10,13,16,18)),("n960dh",(1.5,7,10,13,16,18)),("n2_H",(.6,2,3.5,4.6))):
        print("==",ph); 
        for s0 in S:
            e,z=bande(ph,s0); l=z.mean(1); print("s %4.1f"%s0," ".join("%d"%q for q in l[::4]))
        print("   e "," ".join("%.2f"%q for q in e[::4]))
