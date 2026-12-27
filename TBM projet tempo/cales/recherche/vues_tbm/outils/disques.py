"""contour des disques d'extremite (gradient radial sous-pixel, ellipse par moindres carres) puis triangulation entre les deux photos."""
import sys,numpy as np; sys.path.insert(0,sys.path[0])
from cam import *
from PIL import Image
from scipy.ndimage import map_coordinates,gaussian_filter1d
from scipy.optimize import least_squares
PV="H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/photos_videos/"
F=dict(fhahf554=PV+"TBM960_F-HAHF_2023-05_EBACE_EB237554_3840.jpg",fhahf651=PV+"TBM960_F-HAHF_2023-05_EBACE_EB237651_3840.jpg")
IM={k:Image.open(v).convert("L") for k,v in F.items()}
D={("fhahf554","G_av"):(1709.6,1611.5,11.3,None),("fhahf554","G_ar"):(1887.1,1611.2,10.5,None),("fhahf554","D_av"):(1603.3,1475.8,11.1,(70,110,250,290)),
   ("fhahf651","G_av"):(1898.2,1653.7,10.8,None),("fhahf651","G_ar"):(2066.6,1645.2,10.4,(95,190)),("fhahf651","D_av"):(1627.2,1499.7,10.7,(70,110,250,290)),("fhahf651","D_ar"):(1750.5,1497.5,8,(-30,30,150,360))}
def contour(ph,cx,cy,r,masque,larg=5.0):
    x0,y0=int(cx)-40,int(cy)-40; im=np.asarray(IM[ph].crop((x0,y0,x0+80,y0+80)),float); P=[]
    for th in range(0,360,4):
        if masque:
            m=[(masque[i],masque[i+1]) for i in range(0,len(masque),2)]
            if any(a<=th<=b or a<=th-360<=b for a,b in m): continue
        c,s=np.cos(np.radians(th)),-np.sin(np.radians(th)); t=np.arange(r-larg,r+larg,.1); v=map_coordinates(im,[cy-y0+t*s,cx-x0+t*c],order=3); v=gaussian_filter1d(v,5); g=-np.gradient(v,.1); i=np.argmax(g[5:-5])+5
        if g[i]>2: P.append((cx+t[i]*c,cy+t[i]*s))
    return np.array(P)
def ellipse(P,v0):
    def f(v):
        x,y,a,b,t=v; c,s=np.cos(t),np.sin(t); u=(P[:,0]-x)*c+(P[:,1]-y)*s; w=-(P[:,0]-x)*s+(P[:,1]-y)*c; return (np.hypot(u/a,w/b)-1)*(a+b)/2
    r=least_squares(f,v0,loss="soft_l1",f_scale=.3); return r.x,np.sqrt(np.mean(f(r.x)**2))
def tri(p,q):
    o1,d1=rayon("fhahf554",[p]); o2,d2=rayon("fhahf651",[q]); d1,d2=d1[0],d2[0]; A=np.c_[d1,-d2]; t=np.linalg.lstsq(A,o2-o1,rcond=None)[0]; X1,X2=o1+t[0]*d1,o2+t[1]*d2; return (X1+X2)/2,np.linalg.norm(X1-X2),np.degrees(np.arccos(d1@d2))
if __name__=="__main__":
    E={}
    for (ph,n),(cx,cy,r,m) in D.items():
        P=contour(ph,cx,cy,r,m); v,e=ellipse(P,(cx,cy,r,r*.99,.1)); E[ph,n]=v; print(ph,n,"centre (%.2f, %.2f) axes %.2f x %.2f px, inclinaison %.0f deg, residu %.2f, n=%d"%(v[0],v[1],2*v[2],2*v[3],np.degrees(v[4])%180,e,len(P)),flush=True)
    for n in ("G_av","G_ar","D_av"):
        X,e,ang=tri(E["fhahf554",n][:2],E["fhahf651",n][:2]); 
        print(n,"3D po",X.round(2),"ecart des rayons %.2f po, angle %.1f deg"%(e,ang))
        for ph in ("fhahf554","fhahf651"):
            c=C[ph]; Z=(X-np.array(c["pos"]))@np.array(c["R"])[2]; k=Z*25.4/c["f"]; v=E[ph,n]; print("    %s profondeur %.1f po  %.3f mm/px  disque %.1f x %.1f mm"%(ph,Z,k,2*v[2]*k,2*v[3]*k))
