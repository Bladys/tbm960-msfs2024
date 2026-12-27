"""deplie la face avant (cote sans pneu) des blocs avant F-HAHF : x = longueur (mm), y = distance le long de la pente depuis le bas vif (mm)."""
import sys,numpy as np; sys.path.insert(0,sys.path[0])
from cam import *
from verif import F
from PIL import Image,ImageDraw
from scipy.ndimage import map_coordinates
mm=1/25.4
def deplie(ph,x0,x1,ac,yg,S,lac,d,L=300,k=4,s0=-10,s1=210,marge=20,pente=60):
    n=int((L+2*marge)*k/2); m=int((s1-s0)*k); u=np.linspace(-marge,L+marge,n); s=np.linspace(s1,s0,m); U,Q=np.meshgrid(u,s); sg=np.sign(x1-x0); X=x0+sg*U*mm; p=np.radians(pente)
    A=ac+np.tan(np.radians(lac))*(X-x1)+(S/2-Q*np.cos(p))*mm; Y=yg+Q*np.sin(p)*mm; P=proj(ph,np.c_[X.ravel(),Y.ravel(),A.ravel()])+d
    im=Image.open(F[ph]).convert("RGB"); bx=(int(P[:,0].min())-6,int(P[:,1].min())-6,int(P[:,0].max())+7,int(P[:,1].max())+7); a=np.asarray(im.crop(bx),float); out=np.stack([map_coordinates(a[...,c],[P[:,1]-bx[1]-.5,P[:,0]-bx[0]-.5],order=3).reshape(m,n) for c in range(3)],-1); return u,s,np.clip(out,0,255)
if __name__=="__main__":
    L=300/25.4; yG=-51.69-60/25.4; yD=-49.70-60/25.4; T=[]
    J=[("G_av","fhahf554",80.35-L,80.35,-148.65,yG,198,-.9,(0,3.0),60),("G_av","fhahf651",80.35-L,80.35,-148.65,yG,198,-.9,(-.5,-1.0),60),("D_av","fhahf651",-70.47-L,-70.47,-151.45,yD,176,1.5,(1.0,-1.5),63),("D_av","fhahf554",-70.47-L,-70.47,-151.45,yD,176,1.5,(0,2.5),63)]
    for n,ph,x0,x1,ac,yg,S,lac,d,pe in J:
        u,s,o=deplie(ph,x0,x1,ac,yg,S,lac,d,pente=pe); g=o.mean(-1); sel=(u>70)&(u<230); l=g[:,sel].mean(1); q=np.convolve(l,np.ones(8)/8,"same")
        mi=[i for i in range(20,len(q)-20) if q[i]==q[max(0,i-18):i+19].min()]; ma=[i for i in range(20,len(q)-20) if q[i]==q[max(0,i-18):i+19].max()]
        print(n,ph,"creux a (mm le long de la pente depuis le bas vif):",[round(float(s[i]),0) for i in mi][::-1]); print("      cretes:",[(round(float(s[i]),0),int(q[i])) for i in ma][::-1])
        im=Image.fromarray((255*(np.clip(o/np.percentile(o,99.5),0,1))**.55).astype(np.uint8)).resize((900,900)); dr=ImageDraw.Draw(im)
        for v in range(0,211,10): yy=(210-v)/220*900; dr.line([(0,yy),(12 if v%50 else 30,yy)],fill=(255,255,0)); 
        for v in range(0,301,50): xx=(v+20)/340*900; dr.line([(xx,885),(xx,900)],fill=(0,255,255))
        dr.text((40,5),f"{n} {ph}",fill=(255,255,0)); T.append(im)
    W=Image.new("RGB",(1810,1810)); [W.paste(t,((i%2)*910,(i//2)*910)) for i,t in enumerate(T)]; W.save(sys.path[0]+"/../crops/faces_depliees.png")
